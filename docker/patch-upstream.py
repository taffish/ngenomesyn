"""窄补丁：保留科学绘图逻辑，只规范成功退出并传递 PNG 转换失败。"""
from pathlib import Path
import sys

p = Path(sys.argv[1]) / 'bin/NGenomeSyn'
s = p.read_text()
changes = [
    ('print "Para [NoPng] ,so only SVG file...\\n";\n\t\texit(1);',
     'print "Para [NoPng] ,so only SVG file...\\n";\n\t\texit(0);'),
    ('system (" $convert   $convertPara  $OutPutHere    $bbb   ");\n\t\texit(1);',
     'my @rotate = $convertPara eq "" ? () : ("-rotate", $HashConfi{"global"}{"RotatePng"});\n'
     '\tmy $status = system($convert, @rotate, $OutPutHere, $bbb);\n'
     '\tif ($status != 0) { die "PNG conversion failed (status=$status)\\n"; }\n'
     '\texit(0);'),
]
for old, new in changes:
    assert s.count(old) == 1, 'upstream patch context changed: ' + repr(old)
    s = s.replace(old, new)
p.write_text(s)
