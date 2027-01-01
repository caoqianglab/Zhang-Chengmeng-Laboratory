"""One bounded, memory-only queue per launch, with incremental result delivery."""
import re
import math
import secrets
import threading
import time

_GUARD = threading.Lock()
_JOBS = {}
_LIMIT = 200
_LEASE = 240
_RETAIN = 600
_DELAYS = (2, 6)
_BACKOFF = (15, 30)


class CheckFailed(ValueError):
    """Recoverable question or transport failure, never disagreement."""


def _transient(exc):
    return isinstance(exc,(NotDispatched,CheckFailed,TimeoutError,ConnectionError,OSError)) or bool(
        re.search(r'HTTP (408|425|429|5\d\d)\b|unavailable|interrupted|no usable response|'
                  r'incomplete or invalid answers|回答不完整|格式异常|timeout',str(exc),re.I))



class NotDispatched(ValueError):
    """The provider was never contacted for this operation."""


class Batch:
    def __init__(self, ids, parallel):
        # A client may reuse its run token after release. Give every launch its own
        # server-generated provenance, including when two answer sets are identical.
        self.batch_id = secrets.token_hex(16)
        self.ids = ids
        self.limit = min(parallel, len(ids))
        self.touch = time.monotonic()
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.next = self.active = self.peak = self.calls = 0
        self.records = []
        self.rounds = []
        self.phase = 1
        self.receipt = None
        self.next_try = 0
        self.blocked = False
        self.cooldown = 0
        self.done = self.halted = False

    def snapshot(self, offset, t):
        with self.lock:
            if type(offset) is not int or not 0 <= offset <= len(self.records):
                raise ValueError(t('Invalid batch cursor.', '批次读取位置无效。'))
            self.touch = time.monotonic()
            # Returning a small page avoids repeatedly serializing all prior forms.
            records = self.records[offset:offset+16]
            end = offset + len(records)
            return dict(records=records, offset=end, done=self.done and end == len(self.records),
                        ready=len(self.records), active=self.active, peak=self.peak, calls=self.calls,
                        phase=self.phase, rounds=list(self.rounds), wait=max(0,math.ceil(self.next_try-time.monotonic())),
                        receipt=self.receipt if self.done and end==len(self.records) else None,
                        halted=self.halted, stopped=self.stop.is_set(), limit=self.limit)

    def dispatch(self, model, *args, **kwargs):
        with self.lock:
            if self.halted:
                raise NotDispatched('Batch paused.')
            if self.stop.is_set() or time.monotonic() - self.touch > _LEASE:
                self.stop.set()
                raise NotDispatched('Stopped.')
            self.active += 1
            self.peak = max(self.peak, self.active)
            self.calls += 1
        try:
            return model(*args, **kwargs)
        except ValueError as exc:
            if re.search(r'HTTP (401|402|403|404|429)\b',str(exc)):
                with self.lock:
                    self.halted = True
                    if 'HTTP 429' in str(exc):
                        self.cooldown = max(self.cooldown,1,getattr(exc,'retry_after',0))
                    else:
                        self.blocked = True
            raise
        finally:
            with self.lock:
                self.active -= 1

    def launch(self, execute, data, rows, blocks, form, model, t, resumes, sign):
        retries = data.get('retryRounds',0)
        checkpoints = dict(resumes)
        todo = self.ids
        delayed = {}
        width = self.limit
        try:
            for i in range(retries+1):
                if self.stop.is_set():
                    break
                before = self.calls
                done_before = len(self.records)
                with self.lock:
                    self.halted = False
                    self.phase = i+1
                    self.next = self.cooldown = 0
                data['_retryChecks'] = i < retries
                delayed = self.wave(execute,data,rows,blocks,form,model,t,checkpoints,todo,width,sign)
                completed = sum('answers' in rec for rec in self.records[done_before:])
                attempted = self.next
                queued = todo[attempted:]
                with self.lock:
                    self.rounds.append(dict(phase=i+1,requested=len(todo),started=attempted,
                        passed=completed,failed=attempted-completed,queued=len(queued),calls=self.calls-before,
                        parallel=width,rateLimited=bool(self.cooldown),
                        attemptedIDs=todo[:attempted],passedIDs=[r['id'] for r in self.records[done_before:] if 'answers' in r],
                        repairIDs=list(delayed)))
                if self.blocked or self.stop.is_set() or i>=retries or self.cooldown>120:
                    break
                todo = [x for x in todo if x in delayed or x in queued]
                if not todo:
                    break
                for pid,rec in delayed.items():
                    if 'checkpoint' in rec:
                        checkpoints[pid] = rec['checkpoint']
                width = min(len(todo),max(1,width//2),16 if i==0 else 4)
                delay = max(_BACKOFF[i],self.cooldown) if self.cooldown else _DELAYS[i]
                self.next_try = time.monotonic()+delay
                if self.stop.wait(delay):
                    break
                self.next_try = 0
        finally:
            # Completed records may already have been delivered to the tab. Append
            # residual failures once and retain the last validated partial forms.
            with self.lock:
                known = {r['id'] for r in self.records}
                for pid in self.ids:
                    if pid in known:
                        continue
                    if pid in delayed:
                        self.records.append(delayed[pid])
                    elif pid in checkpoints:
                        self.records.append(dict(id=pid,reason=t('Paused.','已暂停。'),checkpoint=checkpoints[pid]))
                success = [r['id'] for r in self.records if 'answers' in r]
                audit = dict(kind='batch', batchId=self.batch_id, rounds=self.rounds, passed=success, requested=self.ids,
                             calls=self.calls,peak=self.peak,stopped=self.stop.is_set())
                self.receipt = dict(audit,proof=sign(audit,form))
                data.clear()
                self.next_try = 0
                self.done = True

    def wave(self, execute, data, rows, blocks, form, model, t, resumes, todo, width, sign):
        delayed = {}
        start = threading.Event()
        failures = 0
        def submit(*args, **kwargs):
            return self.dispatch(model, *args, **kwargs)
        def worker():
            nonlocal failures
            start.wait()
            while True:
                with self.lock:
                    if self.next >= len(todo) or self.stop.is_set() or self.halted:
                        return
                    pid = todo[self.next]
                    self.next += 1
                state = {}
                retry = False
                try:
                    rec = execute(rows[pid], data, blocks, form, submit, t, self.stop,
                                  resume=resumes.get(pid), checkpoint=state)
                    payload = {k:v for k,v in rec.items() if k!='proof'}
                    if (rec.get('id')!=pid or set(rec.get('answers',{}))!={q['id'] for q in data['questions']}
                            or sign(payload,form)!=rec.get('proof')):
                        raise CheckFailed(t('Incomplete result.','结果未通过完整性检查。'))
                    # Bind each delivered form before it can be paged to the client.
                    payload['batchId'] = self.batch_id
                    rec = dict(payload, proof=sign(payload,form))
                except Exception as exc:
                    retry = _transient(exc)
                    message = str(exc) if isinstance(exc, ValueError) else 'The model request failed.'
                    key = data['connection'].get('key')
                    if key and isinstance(key, str) and key in message:
                        message = 'The model request failed.'
                    if message=='Batch paused.' and data['lang']=='zh':
                        message='批次已暂停。'
                    if data['lang']=='zh' and not any('\u4e00' <= x <= '\u9fff' for x in message):
                        from zh_messages import error
                        message = error(message)
                    rec = dict(id=pid, reason=message[:400], **state)
                with self.lock:
                    if 'answers' not in rec:
                        failures += 1
                        if re.search(r'HTTP (401|402|403|404|429)\b',rec['reason']) or (
                                failures >= max(5, (len(self.ids)+4)//5) and failures*2 >= len(self.records)+1):
                            self.halted = True
                    if retry and data['_retryChecks'] and 'answers' not in rec:
                        delayed[pid] = rec
                    else:
                        self.records.append(rec)
        workers = []
        try:
            for _ in range(width):
                th = threading.Thread(target=worker, daemon=True)
                th.start()
                workers.append(th)
        except RuntimeError:
            # Insufficient thread resources must not silently start a smaller batch.
            self.stop.set()
            self.halted = True
        finally:
            start.set()
            for th in workers:
                th.join()
        return delayed


def start(data, rows, blocks, form, ids, model, execute, t, sign):
    run, selected, parallel = data.get('run'), data.get('ids'), data.get('parallel')
    resumes = data.get('resumes', {})
    if not (isinstance(run,str) and re.fullmatch('[a-zA-Z0-9-]{16,64}',run)
            and isinstance(selected,list) and 1 <= len(selected) <= 200
            and all(x in ids for x in selected) and len(set(selected))==len(selected)
            and isinstance(resumes,dict) and all(x in selected for x in resumes)
            and type(parallel) is int and 1 <= parallel <= _LIMIT
            and type(data.get('retryRounds',0)) is int and data.get('retryRounds',0) in (0,1,2)
            and data.get('approved') is True and isinstance(data.get('connection'),dict)):
        raise ValueError(t('Check the batch, concurrency and approval.', '请核对批次、并行上限及发送授权。'))
    batch = Batch(list(selected), parallel)
    with _GUARD:
        clean()
        if run in _JOBS:
            raise ValueError(t('Duplicate batch ID.', '批次编号重复。'))
        if len(_JOBS) >= 12 or batch.limit + sum(job.limit for job in _JOBS.values() if not job.done) > _LIMIT:
            raise ValueError(t('Finish the previous batch or reduce concurrency.', '请等待上一批次完成或降低并发。'))
        _JOBS[run] = batch
        try:
            threading.Thread(target=batch.launch, daemon=True,
                             args=(execute,dict(data),rows,blocks,form,model,t,resumes,sign)).start()
        except RuntimeError:
            del _JOBS[run]
            raise ValueError(t('Could not start the batch.', '批次启动失败。')) from None
    return dict(started=True,limit=batch.limit)


def clean():
    now = time.monotonic()
    for token, batch in list(_JOBS.items()):
        if batch.done and now-batch.touch > _RETAIN:
            del _JOBS[token]
        elif not batch.done and now-batch.touch > _LEASE:
            batch.stop.set()


def control(action, run, offset, t):
    with _GUARD:
        clean()
        batch = _JOBS.get(run)
        if action=='stop':
            if batch:
                batch.stop.set()
            return {'stopped':True}
        if action=='release':
            if batch:
                if not batch.done:
                    raise ValueError(t('Batch still active.', '批次正在运行。'))
                del _JOBS[run]
            return {'released':True}
        if not batch:
            raise ValueError(t('Batch unavailable. Check this session.', '批次不可用，请检查当前会话。'))
        return batch.snapshot(offset, t)
