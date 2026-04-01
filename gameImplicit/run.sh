mkdir -p output

mplc \
    -I ./ \
    -I ../ \
    -I ../../mpl-sl \
    -I ../../mpl-utils \
    -I ../../mpl-sl/linux \
    -I ../../mpl-utils/linux \
    main.mpl \
    -o output/mpl.ll \
    -triple x86_64-unknown-linux-gnu

clang++ \
    -lm \
    -g \
    ./output/mpl.ll \
    -o ./output/main

./output/main
