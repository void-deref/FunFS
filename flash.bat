@echo off
st-flash --connect-under-reset --reset write FunFS.bin 0x08000000