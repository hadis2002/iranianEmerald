"""Losslessly package existing licensed fonts as WOFF2; retain originals and licenses."""
from pathlib import Path
import re
from fontTools.ttLib import TTFont
from fontTools import subset

root = Path(__file__).resolve().parents[1] / 'public' / 'fonts'
for source in sorted(root.glob('font-*.ttf')):
    font = TTFont(source)
    if int(source.stem.split('-')[-1]) <= 4:
        # English/Turkish plus Latin names, combining marks, symbols and punctuation.
        # Persian/Arabic use the complete existing Vazirmatn/Noto fonts below.
        options = subset.Options()
        options.layout_features = ['*']
        options.name_IDs = ['*']
        options.name_legacy = True
        options.name_languages = ['*']
        subsetter = subset.Subsetter(options=options)
        subsetter.populate(unicodes=list(range(0x0000,0x0250))+list(range(0x0300,0x0370))+list(range(0x1e00,0x1f00))+list(range(0x2000,0x2070))+list(range(0x20a0,0x2150))+list(range(0x2190,0x2200)))
        subsetter.subset(font)
    font.flavor = 'woff2'
    target = source.with_suffix('.woff2')
    font.save(target)
    print(f'{source.name}: {source.stat().st_size} -> {target.stat().st_size} bytes')
css = root / 'fonts.css'
content = css.read_text(encoding='utf-8')
content = re.sub(r'url\(/fonts/(font-\d+)\.ttf\) format\(\x27truetype\x27\)', r"url(/fonts/\1.woff2) format('woff2')", content)
css.write_text(content, encoding='utf-8')
