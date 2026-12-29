[app]
title = Kharcha App
package.name = kharchaapp
package.domain = org.kharcha
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 0.1
requirements = python3,kivy,pyjnius==1.9.0
orientation = portrait
fullscreen = 0
icon.filename = icon.png
android.api = 34
android.minapi = 24
android.ndk = 25b
android.build_tools_version = 34.0.0
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
