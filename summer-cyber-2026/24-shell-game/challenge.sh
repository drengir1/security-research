#!/bin/bash
# سكربت تحقّق — العلم غير مكتوب بشكل مباشر
s="TU9Je3NoM2xsXzBiZnVzYzR0MTBuXzBmZn0="
if [ "$1" == "--unlock" ]; then
    echo "$s" | base64 -d; echo
else
    echo "Access denied. (ما الذي يخزّنه المتغيّر s؟)"
fi
