C="google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --virtual-time-budget=4000"
U=file:///workspace/github-stars/index.html
$C --window-size=1440,1000 --screenshot=preview.png "$U" 2>/dev/null
$C --window-size=1440,1000 --screenshot=preview-light.png "$U#light" 2>/dev/null
$C --window-size=390,844 --screenshot=preview-mobile.png "$U" 2>/dev/null
$C --window-size=1440,1000 --screenshot=preview-palette.png "$U#palette" 2>/dev/null
$C --window-size=1440,2400 --screenshot=preview-full.png "$U#aisub" 2>/dev/null
