# 1. Từ file zip (như cũ)

python extract_keyframes.py videos.zip -o output

# 2. Từ folder có sẵn (KHÔNG giải nén gì, đọc trực tiếp)

python extract_keyframes.py /data/my_clips/ -o output

# 3. Từ folder, tái lập kết quả

python extract_keyframes.py ./clips -o output --seed 42

# 4. Muốn giữ thư mục giải nén lại để kiểm tra

python extract_keyframes.py videos.zip -o output --keep-extracted
