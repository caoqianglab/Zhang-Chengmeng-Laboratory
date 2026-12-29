# Linux verification for version 1.6.0

[Download packages](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/tag/v1.6.0) · [Native build and test run](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/actions/runs/52563259711) · [Exact source](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/tree/5a5927870cc1e83feafcd14099c28f0caf713e9e) · [Linux setup](../../platforms/linux/README.md)

## What travels with a project

The Windows and Linux editions use the same browser interface and project format. The reference for this comparison was the published Windows x64 executable. Its SHA-256 digest and synthetic calculator responses are recorded in [the reference file](../../tests/linux/windows_reference.json). The [asset manifest](../../platforms/linux/public-files.sha256) identifies 53 companion files from the Windows distribution, including public examples, documentation and notices.

We saved an encrypted synthetic study on Windows, opened it on each Linux architecture, added a notebook entry and saved a second encrypted copy. We reopened each returned file in the Windows application using Chrome. Both exchanges preserved the project identifier, creation time, title, question, study area, multilingual text, original note and prior activity history. The second entry had its own identifier in each project. The example passphrase in the [test script](../../tests/linux/transfer.cjs) is public and belongs exclusively to this fixture.

## Scope of the checks

The packages were built separately on native x86_64 and aarch64 Ubuntu 22.04 runners. Each archive was unpacked and checked again on Ubuntu 24.04 of the corresponding architecture.

| Check | Evidence for each architecture |
| --- | --- |
| Research engine | 253 Python tests on Ubuntu 22.04 |
| Published Canadian example | 304 source cells and 138 numerical checks against the archived example |
| Methods toolkit | 40 Windows reference responses, 929 matching table cells including headers, and 40 independent numerical checkpoints in both the source and the packaged application |
| Browser workflows | 13 Chromium suites on the extracted application, including study setup, paired reports, demand, linked evidence, model memory, community reporting and session handling |
| Word exports | Five documents opened and checked for archive integrity and readable document XML. The toolkit report contained at least 40 tables. |
| Distribution | Archive and file digests, permissions, internal links, assets and launch from paths containing spaces and Unicode |
| Desktop integration | Three full cycles on each Ubuntu version, including an occupied port, invalid arguments, shortcut creation and removal, a browser command that waits for a page, 48 status requests across four concurrent workers per cycle, computation, Word generation and graceful shutdown |
| Local access | Rejection of requests with a foreign origin or a stale session token, followed by a fresh token on restart |

The [comparison](../../tests/linux/parity.py) requires exact agreement for displayed cells. For unrounded floating-point metrics the relative tolerance is 10⁻¹¹ and the absolute tolerance is 10⁻¹³. The equivalence test checks a margin at the upper bound of the Windows interval and at one unit of 10⁻¹⁷ on either side. The browser tests exercise model requests with local fixtures. They require no provider credentials and measure application behavior independently of changes at remote services.

## Checks on the public downloads

The [public download tests](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/actions/runs/52564509726) retrieved each archive and its checksum without signing in on Ubuntu 24.04. Both archives matched the digests of the tested builds. These checks repeated the 40 calculator comparisons, Windows fixture import and editing, 13 Chromium suites and five document checks.

A separate layout check opened 15 workspaces at 390, 1024 and 1440 pixels and measured horizontal overflow and rendered text. The Norwegian example tested article import, selection of distinct service rows, rejection of incompatible sections and removal of the original source link when a value was manually changed. Six further tests exercised the shared components for multiple-response identity tables, evidence review, plot labels, article details, table parsing and qualitative coding.

The [download workflow](../../.github/workflows/linux-download.yml) pins the tested source commit and the following release digests.

| Linux build | SHA-256 of the complete archive |
| --- | --- |
| x86_64 | `755a85d99a3298f9d94cdfd59dc17fcd89414d7493494e216c9f57d6217ffd76` |
| aarch64 | `41bf83a36a96b7d463f4478f32f05be8a1d9ebfde3a6bae0e8ba7f6285d29566` |

## Repeat the distribution checks

Use the [build instructions](../../platforms/linux/README.md#from-a-source-checkout) or place the matching archive and checksum in `dist/` in the Linux source tree. With the pinned Python requirements, Node.js 22 and Playwright 1.58.2 with Chromium installed, run the following commands from the repository root.

```sh
archive="dist/ZCL-1.6.0-Linux-$(uname -m).tar.gz"
python -B tests/linux/smoke.py --archive "$archive"
python -B tests/linux/parity.py --archive "$archive"
python -B tests/linux/browser.py --archive "$archive"
python -B tests/linux/transfer.py --archive "$archive"
```

The last command writes the synthetic return file to `dist/transfer.json`. To check the return trip on Windows, use the same source checkout with Node.js, Playwright and Chrome installed. Set `$exe` to the path of the published Windows executable and `$returned` to the copied test file in PowerShell.

```powershell
python -B tests/linux/transfer.py --windows-exe "$exe" --check "$returned"
```

The [workflow](../../.github/workflows/linux.yml) records the environment setup, resource checks, clean extraction and repeated launch tests.
