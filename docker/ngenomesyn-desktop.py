"""容器适配层：为官方 GUI 提供显式输入/输出，不重写绘图或交互逻辑。"""
import os
import sys
from pathlib import Path

sys.path.insert(0, '/opt/ngenomesyn')
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from gui.theme import apply_system_theme
from gui.ui.main_window import MainWindow
from gui.core.conf_io import ConfModel

app = QApplication(sys.argv)
app.setApplicationName('NGenomeSyn')
app.setOrganizationName('NGenomeSyn')
apply_system_theme(app)
win = MainWindow()
out = Path(os.environ['TAFFISH_NGS_GUI_OUTDIR'])
conf = os.environ.get('TAFFISH_NGS_GUI_CONF')
if conf:
    win.model = ConfModel().load(conf)
    win.model.absolutize_paths(Path(conf).parent)
    win.files_panel.sync_genomes(win.model.genome_files)
    win.files_panel.sync_links(win.model.link_files, force=True)
    win._rebuild_param_tabs()
    win.out_name = Path(conf).stem
    win._report_alias_log()
win.out_dir = out
win.files_panel.set_base_dir(out)
win._dirty = False
win._update_title()
win.show()
if conf:
    QTimer.singleShot(500, win._run)
sys.exit(app.exec())
