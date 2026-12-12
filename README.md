<div align="center">

<img src="assets/banner.svg" alt="kanji — systems developer, reverse engineer, pentester" width="1280">

<br>

<a href="https://cyberkanji.pages.dev"><img alt="site" src="https://img.shields.io/badge/cyberkanji.pages.dev-0b0a0a?style=flat-square&labelColor=0b0a0a&color=c0392b"></a>
<a href="mailto:ckvz@protonmail.com"><img alt="email" src="https://img.shields.io/badge/ckvz%40protonmail.com-0b0a0a?style=flat-square&labelColor=0b0a0a&color=c0392b"></a>
<img alt="location" src="https://img.shields.io/badge/UAE-0b0a0a?style=flat-square&labelColor=0b0a0a&color=c0392b">
<img alt="open source" src="https://img.shields.io/badge/open%20source-0b0a0a?style=flat-square&labelColor=0b0a0a&color=c0392b">

</div>

<br>

I tear software apart to find out how it actually works, then build the tool that
proves it. Windows internals, kernel drivers, hypervisors, emulation, anti-cheat
research, offensive security. Everything below is written from scratch and tested
against something real — no wrappers, no copy-pasted starters.

I compete in national cybersecurity competitions, and I have won every hackathon
I have entered.

<br>

## selected work

| | project | what it is |
|---|---|---|
| **01** | [**kagi**](https://github.com/cyberkanji/kagi) | External memory scanner for Windows x64. Pattern scan, module walk, overlay class resolution. Read-only — no injection, no writes. |
| **02** | [**meido**](https://github.com/cyberkanji/meido) | Runs a Windows kernel driver without a kernel. Maps a `.sys` into Unicorn, stubs every `ntoskrnl` import, calls `DriverEntry`, dispatches IOCTLs. |
| **03** | [**oni**](https://github.com/cyberkanji/oni) | Read-only kernel telemetry driver. Process, thread, image and handle notifications into a non-paged ring, served over a `METHOD_NEITHER` IOCTL. |
| **04** | [**shinigami**](https://github.com/cyberkanji/shinigami) | Coverage-guided IOCTL fuzzer. Harvests a driver's control codes, proves which ones it answers by execution, then mutates until the driver faults. |

<br>

<img src="assets/stats.svg" alt="activity, repositories, stars, followers, languages" width="1000">

<br>

## what I work in

<table>
<tr>
<td valign="top" width="33%">

**systems**
<br><sub>
C · C++ · x86-64 assembly
<br>Windows internals · WDM / WDK
<br>kernel drivers · callbacks
<br>hypervisors · VT-x
</sub>

</td>
<td valign="top" width="33%">

**reverse engineering**
<br><sub>
IDA · Ghidra · radare2
<br>x64dbg · WinDbg
<br>static &amp; dynamic analysis
<br>anti-cheat research
</sub>

</td>
<td valign="top" width="33%">

**offensive**
<br><sub>
pentesting · red team
<br>web &amp; network recon
<br>exploit development
<br>emulation · Unicorn
</sub>

</td>
</tr>
</table>

<br>

## the bench

Most of what I build ends up as a tool with a console, a bitmap font and no
framework. This profile is the same: the banner and the activity card above are
generated SVGs — a 5×7 font drawn as rectangles, a heatmap rendered from the
GitHub API, a workflow that refreshes the numbers. Nothing here is a third-party
widget with a theme argument.

```
kanji@bench:~$ ls ~/projects
kagi   meido   oni   shinigami

kanji@bench:~$ cat ./currently
fuzzing windows kernel drivers one engine per execution
```

<br>

<div align="center">
<sub>

[**cyberkanji.pages.dev**](https://cyberkanji.pages.dev) · [**ckvz@protonmail.com**](mailto:ckvz@protonmail.com)

</sub>
</div>
