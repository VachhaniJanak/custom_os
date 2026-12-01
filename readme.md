## Description
It is custom operating system for x86_64 and ARM64 architecture. Build using custom kernel and custom userprograms.

## Build
* Build a kernel and userprograms from it's source code.
* [kernel](https://github.com/VachhaniJanak/probe)
* [userprograms](https://github.com/VachhaniJanak/cup.git)

## Run
* Run OS using QEMU emulator.
```bash
git clone --recurse-submodules https://github.com/VachhaniJanak/custom_os.git
cd custom_os
cd test
python test.py createdisk
python test.py populate-image -a x86_64
python test.py sync-img -a x86_64
python test.py run -a x86_64
```