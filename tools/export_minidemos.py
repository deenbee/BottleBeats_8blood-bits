"""Demos de Bottle Beats mini: mete algunos .btb de sus presets en src/minidemos.blood."""
import os, sys

mini = sys.argv[1] if len(sys.argv) > 1 else 'Q:/BottleBeats-mini'
demos = [('MINI VAMOS 2025', 'Prueba 2025 vamos.btb'), ('MINI TEST 1.9', 'Test 1.9.btb'),
         ('MINI TRACKER', 'TEST_2.btb'), ('MINI FULL', 'TEST_3.btb')]
out = ['/// Generado por tools/export_minidemos.py: demos de Bottle Beats mini (.btb).', 'namespace beats.minidemos', '',
       'pub const COUNT: u64 = %d' % len(demos), '', 'pub fn title(i: u64) -> str {', '    match i {']
out += ['        %d => "%s"' % (i, t) for i, (t, _) in enumerate(demos[:-1])]
out += ['        _ => "%s"' % demos[-1][0], '    }', '}', '', 'pub fn song(i: u64) -> str {', '    match i {']
blobs = [open(os.path.join(mini, 'presets', f), 'rb').read().hex() for _, f in demos]
out += ['        %d => "%s"' % (i, h) for i, h in enumerate(blobs[:-1])]
out += ['        _ => "%s"' % blobs[-1], '    }', '}', '']
open('src/minidemos.blood', 'w', newline='\n').write('\n'.join(out))
