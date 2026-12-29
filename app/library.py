"""Read public indexes or a user-provided bibliography. No disk writes."""
import base64
import csv
import html
import io
import json
import re
import urllib.parse as up
import urllib.request as ur
import urllib.error as ue
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from itertools import islice

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
CROSSREF = "https://api.crossref.org/works"
MAX_RECORDS = 3000
MAX_TEXT = 480_000
DOI = re.compile(r'10\.[0-9]{4,9}/[^\s<>"?#]+', re.I)
DOI_PREFIX = re.compile(r'^(?:doi\s*:\s*|https?://(?:dx\.)?doi\.org/)', re.I)


def tidy(v, limit=1200):
    return " ".join(str(v or "").replace("\x00", "").split())[:limit]


def clean_html(v, limit=1200):
    v = re.sub(r"</?(?:jats:)?(?:p|title|h[1-6]|br|sec)\b[^>]*>", " ", str(v or ""), flags=re.I)
    return tidy(html.unescape(re.sub(r"</?[A-Za-z][^<>]*>", "", v)), limit)


def doi(value):
    value = tidy(value, 1200)
    if re.match(r"^https?://(?:dx\.)?doi\.org/", value, re.I):
        value = up.unquote(up.urlsplit(value).path.lstrip("/"))
    v = DOI_PREFIX.sub("", value).strip()
    if DOI.fullmatch(v):
        return v.lower()
    return ""


def pmid(value):
    token = re.sub(r"^PMID\s*:\s*", "", tidy(value), flags=re.I)
    return token if re.fullmatch(r"[1-9][0-9]{0,11}",token) else ""


def year(value):
    found = re.search(r"(?<!\d)(?:1[0-9]{3}|2[0-9]{3})(?!\d)", tidy(value))
    return found[0] if found else ""


def record(title, authors="", journal="", publication="", identifier="", abstract="",
           source="", url="", **extra):
    identifier = doi(identifier)
    url = tidy(url, 2000)
    if not re.match(r"^https?://[^\s]+$", url, flags=re.I):
        url = ""
    if identifier:
        url = "https://doi.org/" + up.quote(identifier, safe="/:();+-._")
    return dict(title=tidy(title, 1600), authors=tidy(authors, 5000),
                journal=tidy(journal), year=year(publication), doi=identifier,
                abstract=tidy(abstract, 24000), source=source, url=url,
                status="pending", **extra)


class FixedOrigin(ur.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        before, after = up.urlsplit(req.full_url), up.urlsplit(newurl)
        if after.scheme != "https" or after.netloc != before.netloc:
            raise ValueError("The index returned an unsupported redirect.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def request(url, kind="json"):
    if not (url.startswith(BASE) or url.startswith(CROSSREF)):
        raise ValueError("Unsupported literature index.")
    req = ur.Request(url, headers={
        "User-Agent": "ZCL/1.6.1 (local scholarly literature client)",
        "Accept": "application/json" if kind == "json" else "application/xml"
    })
    try:
        with ur.build_opener(FixedOrigin).open(req, timeout=22) as response:
            raw = response.read(14_000_001)
            if len(raw) > 14_000_000:
                raise ValueError("The document is too large. Try fewer records or a local PDF.")
        if kind == "json":
            return json.loads(raw)
        return raw
    except ue.HTTPError as err:
        if err.code == 429:
            raise ValueError("Rate limit reached. Please wait before searching again.") from None
        if err.code == 404:
            raise ValueError("No accessible record at this identifier.") from None
        raise ValueError(f"The index returned HTTP {err.code}. Check the query and try again.") from None
    except (TimeoutError, ue.URLError, OSError, UnicodeError, json.JSONDecodeError):
        raise ValueError("Could not read the index. Check the connection or import a file.") from None


def epmc(query, identifier, low, high, limit, oa, cursor=""):
    q = 'DOI:"' + identifier + '"' if identifier else f"({query})"
    if low or high:
        q += f" AND PUB_YEAR:[{low or 1000} TO {high or 2999}]"
    if oa:
        q += " AND OPEN_ACCESS:Y"
    params = {"query":q, "format":"json", "resultType":"core", "pageSize":limit}
    if cursor:
        params["cursorMark"] = cursor
    raw = request(BASE + "search?" + up.urlencode(params))
    if "hitCount" not in raw:
        raise ValueError("Search could not be interpreted. Check terms and field syntax.")
    rows = []
    for x in (raw.get("resultList") or {}).get("result") or []:
        if not isinstance(x,dict) or not isinstance(x.get("title"),str) or not x["title"].strip():
            continue
        if identifier and doi(x.get("doi")) != identifier:
            raise ValueError("The DOI returned by Europe PMC did not match the requested citation.")
        when = year(x.get("pubYear") or x.get("firstPublicationDate"))
        if when and ((low and when < low) or (high and when > high)):
            continue
        if oa and x.get("isOpenAccess") == "N":
            continue
        types = (x.get("pubTypeList") or {}).get("pubType") or []
        types = [str(v) for v in types if v] if isinstance(types,list) else [str(types)]
        flags = [str(v) for v in types if re.search(r"retract|expression of concern|erratum|correction", str(v), re.I)]
        if (low or high) and not when:
            flags.append("Check publication year against the search window")
        if re.match(r"^\s*(?:retracted|retraction|correction|erratum|expression of concern)\b", x["title"], re.I):
            flags.append("Check editorial notice")
        src, code = tidy(x.get("source")), tidy(x.get("id"))
        journal = ((x.get("journalInfo") or {}).get("journal") or {}).get("title", "")
        pmc = tidy(x.get("pmcid") or (code if src == "PMC" else "")).upper()
        rows.append(record(clean_html(x["title"]), x.get("authorString"), journal,
                           x.get("pubYear") or x.get("firstPublicationDate"), x.get("doi"),
                           clean_html(x.get("abstractText"), 24000), "Europe PMC",
                           f"https://europepmc.org/article/{up.quote(src)}/{up.quote(code)}",
                           pmid=pmid(x.get("pmid")) or (pmid(code) if src == "MED" else ""),
                           pmcid=pmc if re.fullmatch(r"PMC\d+", pmc) else "",
                           oa=x.get("isOpenAccess") == "Y", language=tidy(x.get("language")),
                           license=tidy(x.get("license")), publicationType=tidy(", ".join(types)),
                           notice=tidy(" · ".join(flags))))
    next_cursor = raw.get("nextCursorMark", "") if not identifier and int(raw["hitCount"])>limit else ""
    return dict(name="Europe PMC", query=q, hits=int(raw["hitCount"]), records=rows,
                nextCursor=next_cursor if next_cursor != cursor else "")


def first(value):
    return value[0] if isinstance(value, list) and value else ""


def crossref(query, identifier, low, high, limit, oa, cursor=""):
    params = {"query.bibliographic": query, "rows": limit}
    filters = []
    if low:
        filters.append("from-pub-date:" + low + "-01-01")
    if high:
        filters.append("until-pub-date:" + high + "-12-31")
    if filters:
        params["filter"] = ",".join(filters)
    url = CROSSREF + ("/" + up.quote(identifier, safe="/") if identifier else "?" + up.urlencode(params))
    payload = request(url).get("message")
    if not isinstance(payload,dict) or (identifier and not payload.get("title")) or (not identifier and not isinstance(payload.get("items"),list)):
        raise ValueError("Crossref returned no usable metadata. Retry the query.")
    rows = []
    for x in [payload] if identifier else payload.get("items", []):
        if not isinstance(x,dict):
            continue
        if identifier and doi(x.get("DOI")) != identifier:
            raise ValueError("The DOI returned by Crossref did not match the requested citation.")
        title = first(x.get("title"))
        if not title:
            continue
        authors = []
        for a in (x.get("author") or [])[:120]:
            if not isinstance(a,dict):
                continue
            name = ", ".join(v for v in [a.get("family"), a.get("given")] if v)
            if name or a.get("name"):
                authors.append(name or a["name"])
        pub = first((x.get("issued") or {}).get("date-parts"))
        when = year(first(pub))
        if (low and (not when or when < low)) or (high and (not when or when > high)):
            continue
        notices = [tidy(info.get("type")) for info in (x.get("update-to") or []) if isinstance(info,dict) and info.get("type")]
        rows.append(record(clean_html(title), "; ".join(authors), clean_html(first(x.get("container-title"))),
                           when, x.get("DOI"), clean_html(x.get("abstract"), 24000),
                           "Crossref", x.get("URL"), publicationType=tidy(x.get("type")),
                           language=tidy(x.get("language")), notice=tidy(", ".join(notices))))
    return dict(name="Crossref", query=identifier or up.urlencode(params),
                hits=len(rows) if identifier else int(payload.get("total-results", 0)), records=rows)


def search(data):
    query = tidy(data.get("query"), 1001)
    if not query or len(query) > 1000:
        raise ValueError("Enter search terms or a DOI, up to 1,000 characters.")
    identifier = doi(query)
    provider = data.get("provider", "europepmc")
    low = tidy(data.get("yearFrom"))
    high = tidy(data.get("yearTo"))
    if any(x and not re.fullmatch(r"[12]\d{3}", x) for x in (low, high)) or (high and low and low > high):
        raise ValueError("Use four-digit years in chronological order.")
    try:
        value = data.get("limit",20)
        limit = int(value) if not isinstance(value,bool) and (not isinstance(value,float) or value.is_integer()) else 0
    except (ValueError, TypeError, OverflowError):
        limit = 0
    if not 1 <= limit <= 100:
        raise ValueError("Choose 1–100 records per index.")
    options = {"europepmc": [epmc], "crossref": [crossref], "both": [epmc, crossref]}
    tasks = options.get(provider) if isinstance(provider, str) else None
    if not tasks:
        raise ValueError("Choose Europe PMC, Crossref or both.")
    if data.get("oa") and provider != "europepmc":
        raise ValueError("Open access filtering is available in Europe PMC.")
    cursor = data.get("cursor", "")
    if not isinstance(cursor, str) or len(cursor)>2048 or (cursor and (provider!="europepmc" or identifier)):
        raise ValueError("Use a valid Europe PMC continuation.")
    out = dict(records=[], hits=0, sources=[], warnings=[])
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [(fn, pool.submit(fn, query, identifier, low, high, limit, bool(data.get("oa")), cursor)) for fn in tasks]
        for fn, job in jobs:
            try:
                answer = job.result()
                rows = answer["records"]
                if not isinstance(rows,list) or type(answer.get("hits")) is not int or answer["hits"]<0:
                    raise ValueError("Unexpected response from this index.")
                metadata = {k:v for k,v in answer.items() if k!="records"}
            except Exception as err:
                msg = str(err) if type(err) is ValueError else "Unexpected response. Try this index again."
                out["warnings"].append(("Europe PMC" if fn == epmc else "Crossref") + " — " + msg)
                continue
            out["records"].extend(rows)
            out["hits"] += answer["hits"]
            out["sources"].append(dict(metadata, fetched=len(rows)))
    if not out["sources"]:
        raise ValueError(" ".join(out["warnings"]))
    out["partial"] = bool(out["warnings"])
    return out


def paragraphs(chunks):
    result, n, clipped = [], 0, False
    for label, text in chunks:
        text = " ".join(text.split())
        if not text:
            continue
        for off in range(0, len(text), 4000):
            if n + min(4000,len(text)-off)>MAX_TEXT or len(result) >= 650:
                return dict(passages=result, truncated=True)
            snippet = text[off:off+4000]
            result.append(dict(label=tidy(label, 180) + (f" · part {off//4000+1}" if len(text)>4000 else ""),
                               text=snippet))
            n += len(snippet)
    if not result:
        raise ValueError("No readable passages found. Use a text-based PDF or add evidence manually.")
    return dict(passages=result, truncated=clipped)


def xml_words(node):
    """Flatten inline markup while preserving paragraph boundaries and table separation."""
    if node is None:
        return ""
    out = []
    def visit(el):
        if el.text:
            out.append(el.text)
        for sub in el:
            if sub.tag in ("table-wrap","table","fig","supplementary-material"):
                out.append(" ")
            else:
                block = sub.tag in ("p","break","title","list-item","fn","label")
                if block:
                    out.append(" ")
                # A numeric note or exponent is not a trailing digit of a count.
                if (sub.tag in ("sup","sub","xref") and
                        re.fullmatch(r"[0-9]+", "".join(sub.itertext()).strip())):
                    mark = {"sup":"^", "sub":"_", "xref":""}[sub.tag]
                    out.append(mark + "[" + "".join(sub.itertext()).strip() + "]")
                else:
                    visit(sub)
                if block:
                    out.append(" ")
            if sub.tail:
                out.append(sub.tail)
    visit(node)
    return " ".join("".join(out).split())


def _span(el, key):
    v = el.get(key, "1").strip()
    return int(v) if re.fullmatch(r"[0-9]{1,4}",v) and 1 <= int(v) <= 1000 else 1


def table_segments(wrapper, pmc, order, warnings, grids=None, article_doi=""):
    """Represent one table as caption, readable labeled rows and footnotes."""
    prefix = f"{pmc} · Table {order}"
    printed = xml_words(wrapper.find("label")) or wrapper.get("id", "")
    if printed and printed.lower()!=f"table {order}":
        prefix += " (" + tidy(printed, 52) + ")"
    caption = xml_words(wrapper.find("caption"))
    if caption:
        yield prefix + " · Caption", caption
    tables = list(wrapper.iter("table"))
    if not tables:
        warnings.append(prefix + " has no structured cells. Check the original image or attachment.")
    parent = {}
    for idx, table in enumerate(tables,1):
        name = prefix if len(tables)==1 else prefix+f" · Grid {idx}"
        held, headers = {}, {}
        data_row = source_row = header_count = 0
        last_group = None
        section = ""
        indented = False
        inherited = set()
        grid = dict(pmcid=pmc, doi=article_doi, table=order, table_label=printed,
                    table_id=wrapper.get("id", ""), caption=caption,
                    grid=idx, rows=[])
        valid = True
        direct_rows = len(table.findall("tr"))
        # Carry spans within a table section. Explicit thead and all-th lead rows are headers.
        for group in table:
            if group.tag in ("thead","tbody","tfoot"):
                rows = group.findall("tr")
                held = {}
                section = ""
                indented = False
            elif group.tag=="tr":
                rows = [group]
                direct_rows -= 1
            else:
                continue
            for row_idx,tr in enumerate(rows):
                source_row += 1
                cells = [cell for cell in tr if cell.tag in ("td","th")]
                if not cells:
                    # An empty physical row still consumes one row of an earlier span.
                    held = {col:(v,k-1,w) for col,(v,k,w) in held.items() if k>1}
                    continue
                section_heading = len(cells)==1 and _span(cells[0],"colspan")>1
                header = group.tag=="thead" or (not data_row and group.tag!="tfoot" and
                    not (header_count and section_heading) and
                    all(c.tag=="th" and c.get("scope") not in ("row","rowgroup") for c in cells))
                if not header and last_group=="header":
                    held = {}
                last_group = "header" if header else "data"
                current = {col:v for col,(v,_,_) in held.items()}
                widths = {col:w for col,(_,_,w) in held.items()}
                held = {col:(v,k-1,w) for col,(v,k,w) in held.items() if k>1}
                pos=0
                physical = []
                for cell in cells:
                    while pos in current:
                        pos += 1
                    width, depth = _span(cell,"colspan"), _span(cell,"rowspan")
                    if cell.get("rowspan","").strip()=="0":
                        depth = direct_rows+1 if group.tag=="tr" else len(rows)-row_idx
                    if pos+width>256:
                        warnings.append(name + " exceeds the column limit. Check the original table.")
                        return
                    bad_span = any(cell.get(k,"1").strip() not in (str(span), "0" if k=="rowspan" else str(span))
                                   for k,span in (("rowspan",depth),("colspan",width)))
                    if valid and (bad_span or any(col in current for col in range(pos,pos+width))):
                        valid = False
                        warnings.append(name + " has ambiguous spans. Check the article. CSV unavailable for this grid.")
                    v = xml_words(cell)
                    widths[pos] = width
                    if not header:
                        raw = "".join(cell.itertext())
                        physical.append(dict(column=pos+1,rowspan=depth,colspan=width,value=v,raw_text=raw))
                    for col in range(pos,pos+width):
                        current[col] = v
                        if depth>1:
                            held[col] = (v, depth-1, width if col==pos else 1)
                    pos += width
                if header:
                    header_count += 1
                    for col,v in current.items():
                        levels = headers.setdefault(col, [])
                        if v and (not levels or levels[-1]!=v):
                            levels.append(tidy(v,300))
                    yield name+f" · Header {header_count}", " | ".join(x or "∅" for _,x in sorted(current.items()))
                    continue
                if not data_row:
                    # JATS sometimes splits one printed table into several sibling grids.
                    # Carry a multi-level group header only into a matching repeated-unit grid.
                    if idx==1 and header_count>=2 and any(len(v)>1 for v in headers.values()):
                        parent={k:list(v) for k,v in headers.items()}
                    elif idx>1 and parent and header_count==1 and len(parent)==len(headers):
                        units = [tuple(v) for k,v in headers.items() if k and v]
                        if units and len(set(units))<len(units):
                            for k,h in headers.items():
                                if k and k in parent:
                                    headers[k]=parent[k]+h
                                    inherited.add(k)
                data_row += 1
                footer = group.tag=="tfoot"
                heading = (not footer and section_heading and physical[0]["column"]==1
                           and physical[0]["colspan"]>=len(headers))
                row_label = current.get(0,"")
                if heading:
                    section,indented = row_label,False
                elif section and physical[0]["column"]==1:
                    # A return to the margin ends an indented block of categories.
                    if re.match(r"^[\u2002-\u2007\u3000]",physical[0]["raw_text"]):
                        indented = True
                    elif indented:
                        section,indented = "",False
                kind = "Footer" if footer else "Row"
                locator = name+f" · {kind} {data_row}"
                grid["rows"].append(dict(row=data_row,source_row=source_row,
                    row_kind="footer" if footer else "group" if heading else "data",
                    section=section,row_label=row_label,locator=locator,cells=physical))
                # A merged value belongs to the span as a whole, never to each measure independently.
                entries=[]
                skip_until = -1
                for col,v in sorted(current.items()):
                    if col < skip_until:
                        continue
                    width = widths.get(col,1)
                    skip_until = col+width
                    if heading:
                        entries.append(f"Section = {v or '∅'}")
                        continue
                    labels = list(dict.fromkeys(" / ".join(headers.get(j,[])) or f"Column {j+1}"
                                                for j in range(col,skip_until)))
                    column = " + ".join(labels)
                    entries.append(f"{column} = {v or '∅'}")
                if section and not heading:
                    entries.insert(0,f"Section = {section}")
                yield locator, " | ".join(entries)
        # A grid enters the export only after its last row reaches the reader.
        if not any(row["row_kind"]=="data" and any(c["value"] for c in row["cells"]) for row in grid["rows"]):
            warnings.append(name + " has no readable data rows. Check the original table.")
        elif grids is not None and valid:
            grid["headers"] = [" / ".join(headers.get(k,[])) for k in range(max(headers,default=-1)+1)]
            grid["inherited"] = sorted(k+1 for k in inherited)
            grids.append(grid)
    for j,foot in enumerate(wrapper.findall("table-wrap-foot"),1):
        yield prefix + f" · Notes {j}", xml_words(foot)


def fulltext(data):
    pmc = tidy(data.get("pmcid")).upper()
    if not re.fullmatch(r"PMC\d{1,14}", pmc):
        raise ValueError("Select a record with a valid PMCID.")
    local = 'xmlFile' in data
    if local:
        content=data['xmlFile']
        if not isinstance(content,str) or not content or len(content)>16*1024*1024:
            raise ValueError('Use a UTF-8 JATS article no larger than 12 MB.')
        try:
            raw=base64.b64decode(content,validate=True)
            raw.decode('utf-8-sig')
            if b'\x00' in raw:raise ValueError()
        except (ValueError,UnicodeError):
            raise ValueError('Choose a valid UTF-8 JATS XML article.') from None
    else:
        try:
            raw = request(BASE + pmc + "/fullTextXML", "xml")
        except ValueError as exc:
            raise ValueError(str(exc)+' You can also attach a matching JATS XML file.') from None
    if re.search(rb"<!ENTITY", raw, re.I):
        raise ValueError("This XML uses unsupported entity declarations.")
    try:
        root = ET.fromstring(raw)
    except (ET.ParseError,LookupError,ValueError):
        raise ValueError("This article has no readable open full text at Europe PMC." if not local else "The file is not a readable JATS XML article.") from None
    if local:
        stack=[(root,0)]
        while stack:
            item,depth=stack.pop()
            if depth>128:raise ValueError("The XML structure is too deeply nested.")
            stack.extend((child,depth+1) for child in item)
    for node in root.iter():
        node.tag = node.tag.split("}")[-1]
    body = root.find("body")
    if body is None:
        raise ValueError("Europe PMC provides no open body here. Use an accessible local PDF.")
    article_doi = doi(data.get("doi"))
    matched=False
    for tag in root.findall("./front/article-meta/article-id"):
        value = xml_words(tag)
        if tag.get("pub-id-type") in ("pmc","pmcid","pmcaid") and value:
            if value.upper().removeprefix("PMC")!=pmc[3:]:
                raise ValueError("The article identifier did not match the requested record.")
            matched=True
        if tag.get("pub-id-type")=="doi" and doi(value):
            if article_doi and doi(value)!=article_doi:
                raise ValueError("The article DOI differs from this citation. Check the source record.")
            if doi(data.get("doi"))==doi(value):matched=True
            article_doi = doi(value)
    if local and not matched:raise ValueError("The file needs a matching PMCID or DOI in its article metadata.")
    def walk(parent, section):
        for child in parent:
            if child.tag == "sec":
                title = child.find("title")
                heading = "".join(title.itertext()) if title is not None else section
                yield from walk(child, heading)
            elif child.tag == "p":
                text = xml_words(child)
                if text:
                    yield section, text
            elif child.tag not in ("title", "ref-list", "table-wrap", "table", "fig", "supplementary-material"):
                yield from walk(child, section)
    warnings = []
    wrappers,grids = [],[]
    def locate(node):
        if node.tag in ("table-wrap","table"):
            wrappers.append(node)
        elif node.tag not in ("sub-article","response","ref-list","front"):
            for child in node:
                locate(child)
    locate(root)
    def chunks():
        for i,(sec,text) in enumerate(walk(body,"Body"),1):
            yield f"{pmc} · ¶{i} · {sec}",text
        for i,wrapper in enumerate(wrappers,1):
            yield from table_segments(wrapper,pmc,i,warnings,grids,article_doi)
    result = paragraphs(chunks())
    result.update(tableCount=len(wrappers), tableWarnings=warnings[:10],tableGrids=grids)
    return result


def read_pdf(data):
    from pypdf import PdfReader
    content = data.get("file")
    if not isinstance(content, str) or len(content) > 16 * 1024 * 1024:
        raise ValueError("Use one PDF no larger than 12 MB.")
    try:
        raw = base64.b64decode(content, validate=True)
        if not raw[:1024].lstrip().startswith(b"%PDF"):
            raise ValueError()
        pdf = PdfReader(io.BytesIO(raw))
        if pdf.is_encrypted:
            raise ValueError()
        pages = len(pdf.pages)
        meta = pdf.metadata
        headline = tidy(meta.title, 600) if meta else ""
        collected = paragraphs((f"PDF · p. {i+1}", pdf.pages[i].extract_text() or "") for i in range(min(pages, 120)))
        collected["truncated"] |= pages > 120
    except Exception:
        raise ValueError("Could not extract this PDF. Use a non-encrypted text PDF or paste notes manually.") from None
    return dict(title=headline or "Untitled PDF", pages=pages, **collected)


def ris_rows(text):
    fields, last = {}, ""
    for line in text.splitlines() + ["ER  - "]:
        m = re.match(r"^([A-Z0-9]{2})\s*-\s?(.*)$", line.lstrip())
        if not m:
            if last and line.strip():
                fields[last][-1] += " " + line.strip()
            continue
        key, value = m.groups()
        if key in ("TY", "ER") and fields:
            get = lambda *keys: next((tidy(fields[k][0],24000) for k in keys if k in fields), "")
            # Unqualified accession numbers can belong to unrelated databases.
            med = get("DB").casefold() in ("pubmed", "medline")
            accessions = [v.strip() for v in fields.get("AN",[])]
            pmids = {pmid(v) for v in accessions if med or re.match(r"^PMID\s*:", v, re.I)}
            pmids.discard("")
            pmcs = {v.upper() for v in accessions if re.fullmatch(r"PMC[0-9]{1,14}",v,re.I)}
            yield record(get("TI","T1","CT"), "; ".join(fields.get("AU") or fields.get("A1") or []),
                         get("JO","JF","T2","JA"), get("PY","Y1","DA"), get("DO") or get("UR"),
                         get("AB","N2"), "RIS", get("UR"), language=get("LA"), publicationType=get("TY"),
                         pmid=next(iter(pmids)) if len(pmids)==1 else "",
                         pmcid=next(iter(pmcs)) if len(pmcs)==1 else "")
            fields, last = {}, ""
        if key != "ER":
            fields.setdefault(key, []).append(value)
            last = key


def bib_rows(text):
    pos = 0
    entry = re.compile(r"@([A-Za-z]+)\s*[\{\(]")
    field = re.compile(r"\s*([\w-]+)\s*=\s*")
    while (match := entry.search(text, pos)):
        pos = match.end()
        kind = match.group(1).lower()
        if kind in ("comment", "string", "preamble"):
            continue
        comma = text.find(",", pos)
        if comma == -1:
            break
        pos = comma+1
        fields = {}
        while pos < len(text):
            k = field.match(text, pos)
            if k is None or k.end()>=len(text):
                break
            pos = k.end()
            start = pos
            level = 0
            quote = False
            while pos < len(text):
                char = text[pos]
                if char == "\\":
                    pos += 2
                    continue
                if char == '"' and not level:
                    quote = not quote
                elif char == "{":
                    level += 1
                elif char == "}" and level:
                    level -= 1
                elif char in ",})" and not level and not quote:
                    break
                pos += 1
            value = text[start:pos].strip()
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            value = re.sub(r"(?<!\\)[{}]", "", value)
            fields[k.group(1).lower()] = re.sub(r"\\([&%_$#{}])", r"\1", value)
            if pos>=len(text) or text[pos] != ",":
                break
            pos += 1
        get = fields.get
        yield record(get("title"), re.sub(r"\s+and\s+", "; ", get("author",""), flags=re.I),
                     get("journal") or get("journaltitle") or get("booktitle"), get("year") or get("date"),
                     get("doi") or get("url"), get("abstract"), "BibTeX", get("url"),
                     language=tidy(get("language")), publicationType=kind)


def csv_header(text, kind):
    # Bibliographic text contains punctuation. Infer the dialect from a known
    # title heading rather than the frequency of commas in authors or abstracts.
    normalize = lambda k: re.sub(r"[\W_]+", "", k).lower()
    titles = {"title","articletitle","documenttitle","\u6807\u9898","\u9898\u540d"}
    options = ["\t"] if kind=="tsv" else [",",";","\t"]
    for delimiter in options:
        reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter, strict=True)
        try:
            headings = [normalize(v) for v in next(reader, [])]
        except csv.Error:
            if delimiter == options[-1]:
                raise
            continue
        if titles.intersection(headings):
            break
    else:
        raise ValueError("No titles found. Check the format or include a Title column in the table.")
    return reader, headings


def csv_rows(text, kind):
    reader, headings = csv_header(text, kind)
    named = [k for k in headings if k]
    if len(named)!=len(set(named)):
        raise ValueError("Duplicate column names. Give each bibliography field a distinct heading.")
    for cells in reader:
        if not cells:
            continue
        if len(cells)>len(headings):
            raise ValueError(f"Extra fields at line {reader.line_num}. Check the delimiter and quote fields containing it.")
        row = {k:v for k,v in zip(headings,cells) if k}
        get = lambda *keys: next((row[k] for k in keys if row.get(k)), "")
        pmcid=get("pmcid").upper().strip()
        yield record(get("title","articletitle","documenttitle","\u6807\u9898","\u9898\u540d"),
                     get("authors","author","\u4f5c\u8005"), get("journal","sourcetitle","source","\u671f\u520a"),
                     get("year","publicationyear","date","\u5e74\u4efd"), get("doi","articledoi","url"),
                     get("abstract","abstractnote","\u6458\u8981"), "CSV" if kind=="csv" else "TSV",
                     get("url","link"), pmid=pmid(get("pmid")), pmcid=pmcid if re.fullmatch(r"PMC\d+",pmcid) else "",
                     language=tidy(get("language")))


def ingest(data):
    text = data.get("text", "")
    if not isinstance(text, str) or not text.strip() or len(text)>8_000_000:
        raise ValueError("Use a nonempty text file of up to 8 million characters.")
    if "\x00" in text or "\ufffd" in text:
        raise ValueError("Check the bibliography encoding. Use UTF-8 text without null or replacement characters.")
    text = text.lstrip("\ufeff \n\r")
    kind = tidy(data.get("format")).lower()
    if kind in ("", "auto", "txt"):
        # A title or quoted abstract may itself contain a RIS tag or BibTeX entry.
        # Prefer a recognized table header over tokens inside later data rows.
        try:
            csv_header(text, "csv")
            kind = "csv"
        except (ValueError, csv.Error):
            kind = "ris" if re.search(r"(?m)^(?:TY|TI|T1)\s*-",text) else "bib" if re.search(r"(?m)^\s*@[A-Za-z]+\s*[{(]",text) else "csv"
    if kind in ("bib","bibtex"):
        stream = bib_rows(text)
    elif kind == "ris":
        stream = ris_rows(text)
    elif kind in ("csv","tsv"):
        stream = csv_rows(text, kind)
    else:
        raise ValueError("Choose a RIS, BibTeX, CSV or TSV bibliography.")
    try:
        rows = list(islice(stream, MAX_RECORDS+1))
    except csv.Error:
        raise ValueError("Could not read this bibliography. Check quoting and column lengths.") from None
    if len(rows)>MAX_RECORDS:
        raise ValueError("Split the bibliography into files of at most 3,000 records.")
    found = [r for r in rows if r["title"]]
    if not found:
        raise ValueError("No titles found. Check the format or include a Title column in the table.")
    return dict(records=found, skipped=len(rows)-len(found))


def handle(action, data):
    operation = {"search":search, "fulltext":fulltext, "pdf":read_pdf, "import":ingest}.get(action)
    if operation is None:
        raise ValueError("Unknown library operation.")
    return operation(data)

