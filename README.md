# Cyberpunk-Dashboard
用于监测电脑硬件以及其他状态的软件

## 用来生成ico文件的网站：
https://convertico.com/?utm_source=chatgpt.com#google_vignette

## 打包exe的命令：
pyinstaller -F -w --icon=icon.ico --add-data="icon.ico;." --name="Cyberpunk Dashboard" main.py
