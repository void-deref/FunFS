@echo off
setlocal

if exist build rmdir /s /q build
mkdir build && cd build

if "%1"=="STM32" (
    echo "[INFO] Building stm32f103c8t6 version..."
    cmake -G "MinGW Makefiles" -DCMAKE_TOOLCHAIN_FILE=../arm-none-eabi-toolchain.cmake ..
) else (
    echo "[INFO] Building simulator version..."
    set "PATH=C:\msys64\mingw32\bin;%PATH%"
    cmake -DDEBUG_MODE=ON -DCMAKE_C_COMPILER=C:/msys64/mingw32/bin/gcc.exe ..
)

cmake --build .
endlocal
