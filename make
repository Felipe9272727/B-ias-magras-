#!/bin/bash
set -e
g++ -std=c++17 -O3 -Wextra -Wall -Wno-misleading-indentation -fPIC -shared engine.cpp -o tmp/e.tmp.so
mv tmp/e.tmp.so tmp/e.so
