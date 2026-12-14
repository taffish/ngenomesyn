"""Checked I/O changes to NGenomeSyn v1.50B. No alignment, filtering or rendering changes."""
import hashlib
from pathlib import Path
import sys

def original(name, sha):
    p = Path(sys.argv[1]) / 'bin' / name
    if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
        raise ValueError('unexpected source: ' + name)
    return p, p.read_text()


p, s = original('NGenomeSyn', '7cbef8083b53b1d2d524af2a3e0af466fb11cb6cbca56a1a7d010649b577d419')
changes = [
    (r's/.svg$/.svg/', r's/\.svg\z/.svg/'),
    (r's/.svg$/.png/', r's/\.svg\z/.png/'),
    (r'please check this Genome file\n";exit;', r'please check this Genome file\n";exit(1);'),
    (r'please check this Link file\n";exit;', r'please check this Link file\n";exit(1);'),
    ('print "Para [NoPng] ,so only SVG file...\\n";\n\t\texit(1);',
     'print "Para [NoPng] ,so only SVG file...\\n";\n\t\texit(0);'),
    ('system (" $convert   $convertPara  $OutPutHere    $bbb   ");\n\t\texit(1);',
     'my @rotate = $convertPara eq "" ? () : ("-rotate", $HashConfi{"global"}{"RotatePng"});\n'
     '\tmy $status = system($convert, @rotate, $OutPutHere, $bbb);\n'
     '\tif ($status != 0) { die "PNG conversion failed (status=$status)\\n"; }\n'
     '\texit(0);'),
]
for old, new in changes:
    if s.count(old) != 1:
        raise ValueError('upstream patch context changed: ' + repr(old))
    s = s.replace(old, new)
p.write_text(s)

# Preserve each original conversion loop, including header skips and thresholds.
p, s = original('GetTwoGenomeSyn.pl', '1d299eda6a4ad16e0ced4620a074c3a1a1b448fff238c3071710839c3c02619f')
io = r'''
use File::Basename qw(dirname);
use File::Temp;
use IO::Handle;

sub link_handles {
    my ($source, $dest) = @_;
    die "Expected input, cutoff and output file (or -)\n"
        unless defined($source) && length($source) && defined($dest) && length($dest);
    my ($in, $out);
    if ($source eq '-') {
        open($in, '<&', \*STDIN) or die "stdin: $!\n";
    } elsif ($source =~ /\.gz\z/) {
        open($in, '-|', 'gzip', '-cd', '--', $source) or die "gzip: $!\n";
    } else {
        open($in, '<', $source) or die "Cannot read $source: $!\n";
    }
    if ($dest eq '-' || $dest eq '/dev/stdout') {
        open($out, '>&', \*STDOUT) or die "stdout: $!\n";
        return ($in, $out, undef);
    }
    die "Not a writable regular output: $dest\n" if -l $dest || (-e $dest && (!-f _ || !-w $dest));
    $out = File::Temp->new(TEMPLATE => '.link-XXXXXXXX', DIR => dirname($dest), UNLINK => 1);
    return ($in, $out, $out->filename);
}

sub finish_link {
    my ($in, $out, $tmp, $dest) = @_;
    die "Link input read failed: $!\n" if $in->error;
    close($in) or die "Link input or decompression failed (status=$?): $!\n";
    close($out) or die "Link output close failed: $!\n";
    if (defined $tmp) {
        rename($tmp, $dest) or die "Cannot install $dest: $!\n";
    }
}

'''
for source, dest in [('$InPutFile', '$OutPreFile'), ('$coords', '$syn'), ('$InPutFile', '$OutPreFile')]:
    start = s.index('\tif (' + source + r' =~s/\.gz$/\.gz/)')
    stop = s.index('\tclose OUTSYN;\n\tclose CS;', start)
    body = s[s.index('\n', s.index('\topen (OUTSYN,', start)):stop]
    body = body.replace('<CS>', '<$input>').replace('print OUTSYN ', 'print {$output} ')
    body = body.replace(r'\n";', r'\n" or die "Link output write failed: $!\n";')
    keep = '\tif  ($MinAlnLen<50) {$MinAlnLen=50;}\n'
    replacement = (keep if keep in s[start:stop] else '') + (
        f'\tmy ($input, $output, $pending) = link_handles({source}, {dest});'
        + body + f'\tfinish_link($input, $output, $pending, {dest});')
    s = s[:start] + replacement + s[stop + len('\tclose OUTSYN;\n\tclose CS;'):]
if s.count('Link output write failed') != 4 or s.count('finish_link(') != 3:
    raise ValueError('unexpected conversion loops')
p.write_text(s.replace('use Data::Dumper;', 'use Data::Dumper;\n' + io))
