# Zhang Chengmeng’s Laboratory · Linux

The Linux bundle runs the same local research host, statistical routines and browser interface as the Windows edition. The interpreter and computation libraries travel with the folder. A modern graphical desktop, a current browser and the system certificate store are required. The core workspace runs offline. Literature searches and remote model requests require a network connection.

## Start the workspace

Choose the archive matching `uname -m` on a glibc desktop. The x86_64 build is for Intel or AMD 64-bit computers. The aarch64 build, when available, is for 64-bit ARM computers. Download the matching `.sha256` file into the same directory. In that directory, with just the selected archive for this architecture, run

```sh
sha256sum -c ZCL-*-Linux-$(uname -m).tar.gz.sha256
tar -xzf ZCL-*-Linux-$(uname -m).tar.gz
cd ZCL-*-Linux-$(uname -m)/
./ZCL
```

Extract the entire archive on a filesystem that permits applications to run. Keep the runtime directory beside ZCL. No administrator privileges or system Python installation are needed. If a browser does not open, use the address printed in the terminal. You can also run `./ZCL --no-browser`. Each launch starts a fresh session on this computer's loopback interface.

To add an application menu entry, place the folder in its permanent location, then run `./ZCL --install-desktop`. To remove that entry, run `./ZCL --remove-desktop`. To upgrade, save any open projects, stop the old service, extract the new release into a separate directory and run the install command there. Keep your project files outside the application directory.

## Save, transfer and close

Use the workspace's save control to download the project before leaving. To continue on a different system, open the saved project there with the matching app version. Confirm the sharing permissions for the contents before moving any files. The folder includes a guide, methodological notes and synthetic examples.

Open **Privacy and local session** and stop the service after saving, or press Ctrl+C in the launching terminal. Closing a tab alone can leave the host running until its idle timeout. For managed networks, the launcher honours a configured `SSL_CERT_FILE` or the system CA bundle. Keep certificate verification enabled.

## From a source checkout

With CPython 3.11, pip and venv installed, run `sh platforms/linux/start-source.sh` from the repository root. The first launch installs the pinned requirements in an isolated environment. Subsequent launches reuse it. Set `ZCL_PYTHON=python3.11` to select a specific interpreter. Source mode does not provide the desktop shortcut.

For a native release build, use a clean Linux environment of the target architecture. From the repository root, run

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
PYTHONPATH=app python -B -m unittest discover -s tests
python -B tests/linux/smoke.py
python platforms/linux/build.py
```

The builder checks the pinned versions and verifies an extracted copy in a path containing spaces and Unicode. Its checks include the shared web assets, isolated sessions, bibliography and PDF import, spreadsheet estimates, study planning, paired reports, demand estimates, Word export, desktop registration, shutdown and restart. The archive and checksum appear in `dist` after verification. Repeat the distribution tests with `python -B tests/linux/smoke.py --archive dist/ZCL-*-Linux-$(uname -m).tar.gz`.
