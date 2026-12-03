# 照片插入 Word 工具

一个 Windows 桌面工具，用于把文件夹里的照片批量排成 Word 照片附表。适合整理施工、勘察和现场记录。

![照片插入 Word 工具主界面，已选中含 4 张示例照片的文件夹](docs/screenshots/main-window.png)

## 功能

- 读取所选文件夹中的 JPG、JPEG 和 PNG，按自然顺序排列，例如 `ZK2.jpg` 排在 `ZK10.jpg` 前。
- 支持 A4 每页 2 × 2 张、A3 每页 3 × 3 张，可独立选择横向或竖向。
- 图片保持原比例，按版面空间缩放，并在下方标注文件名（去掉扩展名）。文件名中的中文使用宋体，英文和数字使用 Times New Roman。
- 后台生成 `.docx`，显示处理进度。同名文件会在覆盖前要求确认。
- 默认勾选“生成完成后自动打开 Word”，由 Windows 默认程序打开文档。

## 使用方法

1. 启动 `PhotoToWord.exe`，点击“选择照片文件夹”。
2. 选择页面排版和纸张方向。默认使用 A4 横向。
3. 设置输出位置。默认保存在照片文件夹内，文件名为 `照片汇总.docx`。
4. 点击“生成 Word”。导出后也可以点击“打开所在文件夹”查看结果。

程序只处理所选文件夹的第一层，原照片保留在原处。

## 从源码运行

需要 Windows 和 Python 3.11 或更新版本。在项目根目录打开 PowerShell，创建虚拟环境并运行程序。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

## 测试

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
New-Item -ItemType Directory -Force work | Out-Null
.\.venv\Scripts\python.exe -m pytest --basetemp "work/pytest-$PID"
```

## 构建 Windows 程序

完成开发环境初始化后，在项目根目录运行 `.\build.bat`。构建产物位于 `dist\PhotoToWord\PhotoToWord.exe`，可直接运行。

界面使用 PySide6，照片处理使用 Pillow，文档生成使用 python-docx，Windows 打包使用 PyInstaller。

## 开发日志

项目从最初的批量导出，到纸张方向、自动打开、界面调整和字体配置的演进，见[开发日志](docs/development-log.md)。
