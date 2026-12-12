# キン太のリールをコードだけで作る道具（2026-12-12〜）

ChatGPT解約後の作り方。今までのChatGPT画像を「型紙」にして、文字と表だけを描き直す。キン太・背景・色は型紙のまま。

1. サムネ：`python3 thumb.py templates/thumb_ng.png 出力.png "1行目" "2行目" "3行目" "4行目"`（1・3行目が黒、2・4行目が赤。実務編は templates/thumb_jitsumu.png）
2. 表：`python3 table.py templates/table.png 中身.json 出力.png`（中身の書き方は s99.json。セルの改行は \n で、意味の切れ目に入れる。差が無い行は「ー」）
3. 動画：`python3 render2.py 番号 表.png サムネ.png 出力フォルダ`（11秒）
4. 音楽：`python3 lofi.py bgm.wav 11 種` で自作のフリーBGMを作り、ffmpegで動画に入れる（volume=1.7）。種の数字を変えると曲が変わる
5. 作ったら必ず画像を目で見て、文字のはみ出し・重なりを確かめる
