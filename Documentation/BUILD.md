# Build the X380 Yoga source series

[Overview](../README.md) · [Test record](RELEASE-NOTES.md) · [Inputs and revisions](../reference/SOURCES.md)

## Choose a workflow

**For a clean source checkout** use the steps below. You need Git, the normal [coreboot build prerequisites](https://github.com/coreboot/coreboot/blob/e28e52d7d54aef69f7c4400caed830d008406b39/Documentation/tutorial/part1.md), the x86 cross toolchain and your own validated firmware inputs. For read-only validation use Python 3.10 or newer and ACPICA tools. Go is needed only to regenerate the SPD table.

**For an existing private installation** go to [Personal builds](#personal-builds). Avoid applying the four patches a second time on a branch that already contains these fixes.

## Prepare a fresh tree

Run this block from the root of the downloaded X380 project. It creates a new sibling directory. The explicit base check keeps the patch series independent of subsequent upstream changes.

```bash
(
    set -eu
    project=$PWD
    sha256sum -c SHA256SUMS
    base=e28e52d7d54aef69f7c4400caed830d008406b39
    test ! -e ../coreboot-x380-public
    git clone https://review.coreboot.org/coreboot ../coreboot-x380-public
    cd ../coreboot-x380-public
    git switch -c x380-yoga-public "$base"
    test "$(git rev-parse HEAD)" = "$base"
    git apply --check --index "$project"/patches/26.12/*.patch
    git apply --index "$project"/patches/26.12/*.patch
    git diff --cached --check
    git diff --cached --stat
)
```

The expected result is 15 changed paths. Review the staged diff. Patch 2 touches the GPIO source already modified by patch 1. Patch 4 contains the final EC implementation including all earlier dependencies. Keep the order supplied.

```bash
project=$PWD
cd ../coreboot-x380-public
git diff --cached
```

After reviewing, record the local changes and configure this new checkout.

```bash
git commit -m "Apply the X380 Yoga 26.12 community series"
git submodule update --init --checkout 3rdparty/blobs 3rdparty/fsp \
    3rdparty/intel-microcode 3rdparty/libgfxinit 3rdparty/libhwbase 3rdparty/vboot
test ! -e .config && cp "$project/configs/x380-yoga-edk2.config" .config
make olddefconfig
grep -E '^CONFIG_(BOARD_LENOVO_X380_YOGA|H8_NO_WLAN_SWITCH|DRIVERS_OPTION_CFR|PAYLOAD_EDK2|SMMSTORE|EDK2_CBFS_ASSETS|EDK2_TAG_OR_REV|LOCALVERSION)=' .config
```

All six Boolean options in the check should be enabled. The EDK2 revision begins with `7b08bcaf`. Keep `CONFIG_LOCALVERSION` empty to avoid an old version suffix. The public fragment intentionally omits private inputs and individual SMBIOS defaults.

## Compile and inspect

Build the coreboot toolchain if it is missing. Limit parallel jobs to suit the build host. Check the [board notes](https://github.com/coreboot/coreboot/blob/e28e52d7d54aef69f7c4400caed830d008406b39/Documentation/mainboard/lenovo/skylake.md) and configure only inputs appropriate for your own machine. Confirm the FSP files, microcode, display configuration, firmware policy and flash layout. The fragment alone does not produce a validated replacement for the factory ROM.

```bash
make crossgcc-i386 CPUS=4
make menuconfig
make olddefconfig
make -j4 build/spd.bin build/dsdt.aml
python3 "$project/tools/check-spd.py" . build/spd.bin
iasl -d build/dsdt.aml
python3 "$project/tools/check-dsdt.py" build/dsdt.dsl
```

To compile the complete project with the short version convention, derive it from your actual checkout. Combining the four changes in one local commit affects the count. The short label alone cannot identify the original firmware.

```bash
(
    set -eu
    tag=$(git describe --tags --match '[0-9][0-9].[0-9][0-9]' --abbrev=0 HEAD)
    version="$tag-$(git rev-list --count "$tag"..HEAD)"
    make -j4 KERNELVERSION="$version" COREBOOT_EXTRA_VERSION=
    grep -E '^#define COREBOOT_(EXTRA_)?VERSION ' build/build.h
    cat build/build_info
)
```

## Check the output

These commands read files only. Run them in the coreboot checkout with the same `project` variable set as above.

```bash
(
    set -eu
    cbfs=build/util/cbfstool/cbfstool
    rom=build/coreboot.rom
    test "$(stat -c %s "$rom")" = 16777216
    "$cbfs" "$rom" layout -w
    "$cbfs" "$rom" print
    work=$(mktemp -d)
    "$cbfs" "$rom" extract -n spd.bin -f "$work/spd.bin"
    "$cbfs" "$rom" extract -n fallback/dsdt.aml -f "$work/dsdt.aml"
    python3 "$project/tools/check-spd.py" . "$work/spd.bin"
    iasl -d "$work/dsdt.aml"
    python3 "$project/tools/check-dsdt.py" "$work/dsdt.dsl"
    sha256sum "$rom"
)
```

The test configuration produces the following offsets within the 16 MiB image. Compare the complete map of your running device and candidate independently. In particular, the larger BIOS region contains the variable store and training cache.

| Area | Start | Size |
| --- | ---: | ---: |
| BIOS | 0x700000 | 0x900000 |
| RW_MRC_CACHE | 0x700000 | 0x010000 |
| SMMSTORE | 0x710000 | 0x080000 |
| FMAP | 0x790000 | 0x001000 |
| COREBOOT | 0x791000 | 0x86f000 |

**Stop if the layouts differ.** An earlier experimental image placed COREBOOT at 0x1B1000. An update based on the wrong layout can overwrite boot-critical data. A valid SPD table and DSDT do not prove that the entire ROM is safe. Keep a verified private backup of the current flash chip, preserve device-specific regions and prepare an external recovery method. This repository performs no flash writes.

## Personal builds

On the maintainer's machine, the separate Python tool `coreboot-profile.py` applies device identity during the build. Its files, working defconfig, board inputs and archived payload remain local. The public series does not depend on access to that tool.

For an **already configured** installation of the tool (workflow verified against version `2026.12.31-4`), run in the private coreboot directory. Use your own local profile identifier. Do not copy the resulting logs to a public issue.

```bash
./coreboot-profile.py --version
./coreboot-profile.py --list
read -r -p 'Local device profile: ' profile
./coreboot-profile.py "$profile" --build --seabios github:v0.16.0 --short-seabios
```

- The tool uses committed changes from `x380-yoga-local` in a temporary checkout. Uncommitted edits are absent. An ordinary build uses the local branch. Add `--latest` only for an intentional upstream replay.
- The private profile supplies `SYSTEM_SERIAL`, `SYSTEM_PRODUCT`, `SYSTEM_SKU`, `SYSTEM_UUID` and `BOARD_SERIAL`. Keep profile files at mode 0600. A full Yoga build in this tool revision also checks two distinct, verified local GbE profiles. Never invent a second identity to satisfy that check.
- EDK2 remains primary. The example adds ReBIOS and requests a short SeaBIOS version. Omitting both legacy options uses the locally archived payload in this workflow.
- Keep the verified image, input hashes, configuration, build log and `revision.txt` together in private storage. A display version such as `26.12-202` is insufficient to reconstruct a build.
