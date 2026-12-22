# OZW672 system definition for the Brötje LMS15 (device family 163)

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/lubosstrejcek)

Siemens **OZW672** web servers do not recognise the **Brötje LMS15** boiler controller
(ISR plus / ISR Plus control). After connecting it to the LPB/BSB bus, the OZW reports
**"Version not supported"** ("Verze není podporována") and shows no data points. The
official Siemens system definition has no description for device family 163 (0xA3), the
family Brötje uses for its LMS15, and older packages do not have one either.

This repository holds a system definition package that adds it. With it, the OZW
generates the full boiler tree: **25 menus, 933 data points**, of which 378 are writable
with the Administrator account.

> Unofficial. Not made, tested or approved by Siemens or August Brötje GmbH.
> Use at your own risk and write only to data points you understand.

## Tested with

| | |
|---|---|
| Web server | Siemens OZW672.01, hardware 3.00, firmware 12.00 (build 12.0.0.5), bus module LPB/BSB 1.01 |
| System definition | Siemens 02.36.1 + this addition |
| Boiler | Brötje WGB EVO 28 i, ISR plus control |
| Controller | LMS15.003A100, software 4.6, device family 163, variant 5, BSB address 1 |

Reading works since 27 Nov 2026. Writing was verified on the heating-circuit-1 operating mode
(Automatic → Protection → Automatic) and on the gas metering switch.

## What is inside

| Path | Content |
|---|---|
| `sysdef/OZW672_Systemdefinition_V02.36.1.sysdef2` | ready-to-upload package |
| `tools/build_sysdef.py` | rebuilds that package from the official Siemens 02.36.1 file |
| `tools/apw_dump.py`, `tools/apw_const.py` | helpers used to read the `.apw` device descriptions |
| `docs/datapoints-cs.md` | every data point the OZW shows for the LMS15, by menu (Czech UI texts) |

SHA-256 of the package:

    5c68253d3b938af99e88c0f93484b4f6cda8cb5649f852aef875719bcbc20e5f

The official Siemens 02.36.1 package it is built from (18 436 053 bytes):

    554c6c50b7ae1510ea535d37b39e00bf843326b37d7ff7c782c399bf2d180a46

## How it works

A `.sysdef2` file is a plain 7-Zip archive with no signature:

    sysdef/sysdata.version        version of the package
    sysdef/catalog/lpb.sdf        SQLite catalogue of texts and units (16 languages)
    sysdef/dd/*.apw               one description per controller type
    sysdef/deviceicons/*.png      one icon per controller type

The OZW picks a description by its **file name**: `D` + device family (4 hex digits) +
variant (2 hex) + index (1 hex). The LMS15 reports family 163 / variant 5, so the OZW
looks for `D00A305*.apw` and finds nothing.

The package already contains an LMS15 description for another boiler brand,
`D00C4014.apw` (family 196, variant 1). This repository adds two copies of it:

| File | Supported version range in the header |
|---|---|
| `D00A3050.apw` | widened (`00 00 01` … `01 00 01`) |
| `D00A3051.apw` | exactly `00 01 08` (object directory 1.8) |

Only the two 3-byte version records in the header differ from `D00C4014.apw` (offsets 88
and 119); the icons are copies of `D00C4014.png`. Nothing else in the package is changed.

**Packing matters.** The OZW accepts the archive only as LZMA2 with a 2 MB dictionary in
4 MB solid blocks. The same content packed as LZMA in one block is rejected with
"Incompatible version":

    7zz a -t7z -m0=LZMA2:d=2m -ms=4m out.sysdef2 sysdef

## Install

1. OZW web interface → *File transfer* → *Update* → *System definition* → upload
   `OZW672_Systemdefinition_V02.36.1.sysdef2`.
2. Wait for the restart.
3. *Device list* / *Manage connected devices* → tick both **OZW672.01** and **LMS15** →
   **Generate**.

Until the pages are generated again, reading boiler points fails with "read failed".
Generating changes the data point IDs; the bus addresses stay the same.

To go back, upload the original Siemens package and generate again. Uploading the original
later (for example during a service visit) removes the LMS15 description again.

## Rebuild from the official package

Requires Python 3.9+ and 7-Zip (`7zz`, `7z` or `7za`):

    python3 tools/build_sysdef.py OZW672_Systemdefinition_V02.36.1.sysdef2 out/OZW672_LMS15.sysdef2

The script checks that the LMS15 source description is the 02.36.1 original and prints the
SHA-256 of both new descriptions, which must match the ones in this package.

## Known limits

- The description comes from another brand's LMS15, so a few points are not answered by
  the Brötje controller and stay at `----`, even with the burner running: in
  *Source diagnostics* the water pressure, flue gas temperature, boiler pump Q1 and its
  speed, flow, and primary temperature. Water pressure is available under *Information*.
- Do not write in *Sitherm Pro*, *Burner control*, *Input/output test*,
  *Maintenance/Service* or *Configuration*.
- A description made by Brötje itself would cover all points. If you have one, an issue or
  pull request is welcome.

## Česky (krátce)

Webový server Siemens OZW672 hlásí u regulátoru Brötje LMS15 „Verze není podporována“,
protože balík definic Siemens nemá popis pro rodinu přístrojů 163. Tento balík ho přidává
(dvě upravené kopie popisu LMS15 `D00C4014`). Nahrát přes *Přenos souborů → Aktualizace →
Definice systému*, po restartu označit OZW672.01 i LMS15 a dát **Generovat**. Seznam všech
933 bodů je v `docs/datapoints-cs.md`.

## Support

If this saved you a service visit or a weekend, you can
[buy me a coffee](https://buymeacoffee.com/lubosstrejcek). ☕

<a href="https://buymeacoffee.com/lubosstrejcek"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="45"></a>

## License

Scripts and documentation: MIT, see [LICENSE](LICENSE). The Siemens system definition
inside `sysdef/` remains Siemens property; only the two added descriptions are changes
made here.
