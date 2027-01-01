# 张橙萌的实验室 · Linux 简体中文版 1.8.6

Linux 版与 Windows 版共用本地研究服务、统计计算程序和浏览器界面。解释器与计算库随软件一同提供。使用时需有图形桌面、近期版本的浏览器及系统证书库。核心工作区支持离线使用，文献检索和远程模型请求需要网络连接。

## 启动工作台

在使用 glibc 的 Linux 桌面系统中，打开终端并运行 `uname -m` 查看处理器架构。Intel 或 AMD 的 64 位电脑请选择 `ZCL-1.8.6-Linux-x86_64-zh-CN.tar.gz`，64 位 ARM 电脑请选择 `ZCL-1.8.6-Linux-aarch64-zh-CN.tar.gz`。将压缩包和同名的 `.sha256` 校验文件下载到同一目录。进入该目录，按顺序执行以下命令。第一条命令显示校验通过后再解压。

```sh
sha256sum -c "ZCL-1.8.6-Linux-$(uname -m)-zh-CN.tar.gz.sha256"
tar -xzf "ZCL-1.8.6-Linux-$(uname -m)-zh-CN.tar.gz"
cd "ZCL-1.8.6-Linux-$(uname -m)-zh-CN"
./ZCL
```

请将压缩包完整解压到允许运行程序的文件系统中，保持 `runtime` 目录和 `ZCL` 位于同一目录。启动软件无需管理员权限，也无需另行安装 Python。若浏览器没有自动打开，请在浏览器中访问终端显示的地址。也可以运行 `./ZCL --no-browser` 手动打开页面。每次启动都会在本机回环接口创建独立会话。

如需在应用程序菜单中添加入口，先将文件夹放到准备长期存放的位置，再在该目录中运行 `./ZCL --install-desktop`。如需移除入口，运行 `./ZCL --remove-desktop`。升级前请保存全部已打开的项目，停止旧版本服务，将新版解压到另一目录，然后在新目录重新执行安装菜单入口的命令。请把项目文件保存在软件目录之外。

## 保存、迁移与关闭

退出前，请在工作台中选择**保存项目**，将项目下载到本机。若需在另一系统上继续工作，请在该系统中用相同版本的软件打开已保存的项目。移动文件前，请先确认其内容的分享权限。软件目录还包含操作指南、方法说明和合成数据示例。

保存后可打开**隐私与本地会话**，停止服务，也可以在启动软件的终端按 Ctrl+C。仅关闭浏览器标签页时，本地服务可能会继续运行，直至空闲超时。在受管理的网络中，启动器会采用已配置的 `SSL_CERT_FILE` 或系统 CA 证书包。请保持证书验证开启。

## 从源代码启动

请安装 CPython 3.11、pip 和 venv。在仓库根目录运行以下命令，创建独立环境、安装指定版本的依赖项，并启动中文界面。

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python -B app/main.py --zh
```

再次启动时，进入仓库根目录，激活已有环境，然后执行最后一条命令即可。如需使用 Linux 源码启动脚本，可在仓库根目录运行 `sh platforms/linux/start-source.sh`。脚本首次运行时自动安装指定版本的依赖项，后续启动复用该环境。设置 `ZCL_PYTHON=python3.11` 可指定解释器。源码启动模式不提供桌面快捷方式。

## 构建发行包

请在与目标处理器架构相同的全新 Linux 环境中进行原生构建。在仓库根目录执行以下命令。

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
PYTHONPATH=app python -B -m unittest discover -s tests
python -B tests/linux/smoke.py
python platforms/linux/build.py
python -B tools/locale/package.py "dist/ZCL-1.8.6-Linux-$(uname -m).tar.gz"
```

构建程序会核对依赖版本，将发行包解压至包含空格和 Unicode 字符的路径并进行验证。检查范围包括共用的网页资源、会话隔离、书目与 PDF 导入、电子表格估计、研究规划、配对应答、需求估计、Word 导出、桌面菜单注册、关闭与重启。验证通过后，压缩包及其校验文件将写入 `dist`。最后一条命令根据英文发行包生成中文发行包。如需对原始发行包重新运行分发测试，请执行以下命令。

```sh
python -B tests/linux/smoke.py --archive "dist/ZCL-1.8.6-Linux-$(uname -m).tar.gz"
```
