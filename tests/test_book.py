import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lfs"))
import book  # noqa: E402

PAGE = """<h1 class="sect1"><a id="x"></a>5.2.&nbsp;Binutils-2.47 - Pass 1</h1>
<pre class="userinput"><kbd class="command">mkdir -v build
cd       build</kbd></pre>
<pre class="screen"><code class="computeroutput">not a command</code></pre>
<pre class="root"><kbd class="command">echo "a &amp;&amp; b" &gt; f
exec /usr/bin/bash --login</kbd></pre>"""


class BookTest(unittest.TestCase):
    def test_parse(self):
        page = book.parse(PAGE)
        self.assertEqual(page.title, "5.2. Binutils-2.47 - Pass 1")
        self.assertEqual(len(page.blocks), 2)
        self.assertNotIn("not a command", "".join(page.blocks))

    def test_script_is_valid_bash_without_exec(self):
        out = book.script([("b", book.parse(PAGE))], ["binutils-2.47.tar.xz"], "/sources")
        self.assertIn("tar -xf binutils-2.47.tar.xz", out)
        self.assertIn('echo "a && b" > f', out)
        self.assertNotIn("exec ", out)
        subprocess.run(["bash", "-n"], input=out, text=True, check=True)

    def test_tarball_names(self):
        sources = ["gcc-16.2.0.tar.xz", "linux-7.1.8.tar.xz", "tcl8.6-src.tar.gz", "m4-1.4.21.tar.xz"]
        for title, want in (("5.5. Libstdc++ from GCC-16.2.0", sources[0]),
                            ("5.3. GCC-16.2.0 - Pass 1", sources[0]),
                            ("5.4. Linux-7.1.8 API Headers", sources[1]),
                            ("6.2. M4-1.4.21", sources[3]),
                            ("7.5. Creating Directories", None)):
            self.assertEqual(book.tarball(title, sources), want)
        with self.assertRaises(SystemExit):
            book.tarball("6.3. Bash-5.3", sources)

    def test_chapter_pages(self):
        links = ["chapter05/introduction.html", "chapter05/binutils-pass1.html",
                 "chapter05/gcc-pass1.html#x", "chapter05/gcc-pass1.html", "chapter06/m4.html"]
        self.assertEqual(book.chapter_pages(links, 5), ["binutils-pass1", "gcc-pass1"])


if __name__ == "__main__":
    unittest.main()
