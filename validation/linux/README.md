# Verification of the English and Simplified Chinese editions

[Version 1.7.0](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/tag/v1.7.0) · [Native builds and test logs](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/actions/runs/52645206910) · [Tested source](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/tree/775891f8902c4ea76765c0390fda45044729163e) · [Published packages](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/actions/workflows/linux-download.yml)

## Cross-language checks

Each platform build produces one executable for both editions. A language marker beside the portable application selects the Chinese interface at launch. The language catalogs operate on application resources. The workbench preserves imported text, participant-defined labels, source identifiers and stored project fields. A project reopened in another language retains the text previously saved in its findings.

| Check | Procedure |
| --- | --- |
| Reproducible interface | Rebuild all 15 localized files and compare them with the source tree. |
| Numerical equivalence | Check one numerical result from each of 40 methods in both languages. Compare the English responses against the Windows reference, covering 929 table cells. |
| Font availability | Disable access to installed fonts in Chromium, inspect the rendered face and verify the packaged FangSong fallback. Check the exported survey and interval chart separately. |
| Project exchange | Save a Chinese project, open and save it in English, then reopen it in Chinese. Check the title and question in both scripts. |
| Display | Open all 15 pages at 390, 1,024 and 1,440 pixels and check their widths and the placement of the footer. |
| Editable output | Inspect styles, table cells, page numbers, headers and footers in the Word XML. Generate a report containing 40 results tables. |
| Model and memory | Use a private loopback fixture with a temporary credential. Check consent, two successive requests, memory selection, erasure of recent turns and reopening of a saved project. |
| Distribution | Verify both archive families on Windows x64 and Linux x86_64 and aarch64. Test Linux desktop entries and extraction in a path containing spaces and Chinese characters. |

The automated model tests here use a local fixture. The hosted service measurements below belong to version 1.6.1.

### Repeating the checks

Use the build environment described in the [Linux guide](../../platforms/linux/README.md) or the [Windows instructions](../../README.md#verification-and-source). Install Playwright and Chromium as described in the [browser test](../../tests/linux/browser.py). From the repository root, run

```sh
python -B tools/locale/build.py --check
python -B tests/linux/chinese.py
```

Pass `--archive` followed by the Chinese package path to the second command to check the native release on its target system. Use `tests/linux/parity.py` and `tests/linux/browser.py` with the English archive for the reference comparison and the broader browser suite.

---

## Linux verification for version 1.6.1

[Download packages](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/tag/v1.6.1) · [Native build and test run](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/actions/runs/52637145026) · [Exact source](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/tree/c889f2fbbfe2bf3f8238cd80067fde3b57a28e99) · [Linux setup](../../platforms/linux/README.md)

## What travels with a project

The Windows and Linux editions use the same browser interface and project format. Each 1.6.1 build was checked against the Windows 1.6.0 reference. Its SHA-256 digest and synthetic calculator responses are recorded in [the reference file](../../tests/linux/windows_reference.json). The [asset manifest](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/blob/v1.6.1/platforms/linux/public-files.sha256) identifies 53 companion files from the Windows distribution, including public examples, documentation and notices.

We saved an encrypted synthetic study on Windows, opened it on each Linux architecture, added a notebook entry and saved a second encrypted copy. We reopened each returned file in Windows 1.6.0 and 1.6.1 using Chrome. Both exchanges preserved the project identifier, creation time, title, question, study area, multilingual text, original note and prior activity history. The second entry had its own identifier in each project. The example passphrase in the [test script](../../tests/linux/transfer.cjs) is public and belongs exclusively to this fixture.

## Scope of the checks

The packages were built separately on native x86_64 and aarch64 Ubuntu 22.04 runners. Each archive was unpacked and checked again on Ubuntu 24.04 of the corresponding architecture.

| Check | Evidence for each architecture |
| --- | --- |
| Research engine | 258 Python tests on Ubuntu 22.04 |
| Published Canadian example | 304 source cells and 138 numerical checks against the archived example |
| Methods toolkit | 40 Windows reference responses, 929 matching table cells including headers, and 40 independent numerical checkpoints in both the source and the packaged application |
| Browser workflows | 14 Chromium suites on the extracted application, including study setup, paired reports, demand, linked evidence, model memory, community reporting and session handling |
| Word exports | Five documents opened and checked for archive integrity and readable document XML. The toolkit report contained at least 40 tables. |
| Distribution | Archive and file digests, permissions, internal links, assets and launch from paths containing spaces and Unicode |
| Desktop integration | Three full cycles on each Ubuntu version, including an occupied port, invalid arguments, shortcut creation and removal, a browser command that waits for a page, 48 status requests across four concurrent workers per cycle, 16 simultaneous web asset requests, computation, Word generation, shutdown and immediate reuse of the same port |
| Local access | Rejection of requests with a foreign origin or a stale session token, followed by a fresh token on restart |

The [comparison](../../tests/linux/parity.py) requires exact agreement for displayed cells. For unrounded floating-point metrics the relative tolerance is 10⁻¹¹ and the absolute tolerance is 10⁻¹³. The equivalence test checks a margin at the upper bound of the Windows interval and at one unit of 10⁻¹⁷ on either side. The automated build tests exercise model requests with local fixtures. They require no provider credentials and measure application behavior independently of changes at remote services.

## Live model connections and memory

The same four tasks were completed with `deepseek-flash` and `deepseek-v4-pro` in each of the three packaged applications. The Linux hosts ran locally in x86_64 and aarch64 Debian virtual machines. Chrome on the Windows test computer drove the browser interface of each host. Each application connected directly to the provider. The hosted model identifiers below are the aliases returned for this run.

| Synthetic request | Required observation | Linux x86_64 | Linux aarch64 | Windows x64 |
| --- | --- | ---: | ---: | ---: |
| Select a saved memory | Return the marker and 25% for 17 events among 68 eligible responses out of 85 total | 2/2 | 2/2 | 2/2 |
| Deselect memory and include the last exchange | Recover the same marker and 25% from the conversation | 2/2 | 2/2 | 2/2 |
| Clear conversation with no memory selected | Return ABSENT without repeating the previous marker | 2/2 | 2/2 | 2/2 |
| Edit memory, save, reopen and explicitly reselect | Return a new marker and 20% for 17 events among 85 eligible responses out of 170 total | 2/2 | 2/2 | 2/2 |

Each cell represents one call to each model. The checks covered the selected denominator, exact marker, clearing and return of context. The response wording and token counts varied. The request text matched the preview and the exported run record in all 24 cases. Every request required new approval. Each submitted credential cleared after use. Reopening the synthetic project restored the edited memory with no selected entries, prior conversation or saved credentials.

A separate [seven-request offline regression](../../tests/memory-withdrawal.cjs) checks withdrawal followed by re-inclusion, editing and restoring a field, dependencies through earlier turns, saved answers, explicit review and project reopening. A cancelled connection dialog clears its key field. These tests can run without a provider account.

## Package checks

The three applications served the same 27 web assets after normalization of the session token and version placeholder in the entry page. The layout check opened 15 workspaces at 390, 1024 and 1440 pixels and measured horizontal overflow and rendered text. The Norwegian example tested article import, selection of distinct service rows, rejection of incompatible sections and removal of the original source link when a value was manually changed. The first run under CPU emulation exceeded the 4.5-second interface wait during initial statistical library loading. Both virtual machines passed the unchanged checks on repeat.

The [download workflow](../../.github/workflows/linux-download.yml) pins the tested source commit and checks the public Linux archives on native Ubuntu 24.04 runners.

| Build | SHA-256 of the complete archive |
| --- | --- |
| Linux x86_64 | `a0e91faeab2a92c376cb826e9bcd8a98c14c1af4ef10e12f1492d09be17ca052` |
| Linux aarch64 | `f35add4bb1b9eda0a26e6d351c2abccf38bca35cce20978777f07e5780fb6be4` |
| Windows x64 | `8c47fc1e9d0b46bafdf42a9deb021c9b5aa725347fd1f8efb10149f8010c850a` |

## Repeat the distribution checks

Use the [build instructions](../../platforms/linux/README.md#from-a-source-checkout) or place the matching archive and checksum in `dist/` in the Linux source tree. With the pinned Python requirements, Node.js 22 and Playwright 1.58.2 with Chromium installed, run the following commands from the repository root.

```sh
archive="dist/ZCL-1.6.1-Linux-$(uname -m).tar.gz"
python -B tests/linux/smoke.py --archive "$archive"
python -B tests/linux/parity.py --archive "$archive"
python -B tests/linux/browser.py --archive "$archive"
python -B tests/linux/transfer.py --archive "$archive"
```

The last command writes the synthetic return file to `dist/transfer.json`. To check the return trip on Windows, use the same source checkout with Node.js, Playwright and Chrome installed. Set `$exe` to the path of the reference Windows 1.6.0 executable and `$returned` to the copied test file in PowerShell.

```powershell
python -B tests/linux/transfer.py --windows-exe "$exe" --check "$returned"
```

The [workflow](../../.github/workflows/linux.yml) records the environment setup, resource checks, clean extraction and repeated launch tests.
