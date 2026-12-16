@echo off
st-flash --connect-under-reset --reset write build/FunFS.bin 0x08000000