#!/bin/bash
echo "============================================"
echo "  Biologija Pretraga - Instalacija"
echo "============================================"

if ! command -v python3 &> /dev/null; then
    echo "[GRESKA] Python3 nije instaliran!"
    echo "Instaliraj: sudo apt install python3 python3-pip"
    exit 1
fi

echo "Instaliram potrebne pakete..."
python3 -m pip install flask Pillow --quiet 2>/dev/null || pip3 install flask Pillow --quiet

echo ""
echo "============================================"
echo "  Pokrecem server..."
echo "  Otvori u browseru: http://localhost:5000"
echo "============================================"
echo ""

python3 app.py
