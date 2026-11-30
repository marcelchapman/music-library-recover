# Desktop prototype

Open a terminal in the repository root. On macOS, with Python 3.12 installed, create an isolated environment, install Qt for Python, then launch the app.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r python/requirements.txt
.venv/bin/python -B python/app.py
```

Choose the original and current library folders, then select **Compare libraries**. Results show paths relative to the original library. If an entire folder is missing, its row covers all of its subfolders.

The comparison reads directory names and matches their spelling exactly. It ignores files and links inside the libraries. A link as the selected library itself is rejected if the folder picker returns it as a link. An access error stops the scan and displays an error. For a consistent result, wait until any file transfers finish before comparing.

Run the filesystem tests on fictional folders without installing Qt. The selection test also runs when Qt is installed.

```sh
python3.12 -B -m unittest discover -s python -v
```

## Recover selected folders

After comparing, check the folders you want to recover, or use **Select all**. Choose a recovery destination, select **Recover selected**, and review the estimated size and any skipped entries. **Start recovery** approves the copy. The size estimate sums regular-file sizes. Disk allocation and space available during recovery can differ.

Recovered folders go under `MP3`, `AIFF`, `MIXED`, or `UNCLASSIFIED` with their relative hierarchy, regular files, empty subdirectories, and ordinary timestamps and permissions where supported. **No audio found** and **Unclassified** recover under `UNCLASSIFIED`. **Format unavailable** remains ineligible until a successful rescan. A folder containing a link, filesystem redirect, or special item is skipped as a whole.

Recovery opens the libraries for reading. The filesystem may update access timestamps during scans and copies. The destination must already exist, be separate from both libraries, and have enough free space. Recovery rechecks paths, conflicts, and source identities and change times. Each transfer is staged in its own hidden folder in the destination. Recovery compares the copied byte count and SHA-256 digest before publishing the folder with an exclusive rename. An existing final path is skipped, including one created just before publication. A filesystem without exclusive publication support fails the transfer safely.

On Linux, recovery uses `/proc/self/mountinfo` to detect overlapping bind-mount aliases and reject mounted subtrees on the paths it copies or publishes. Linux publication uses `renameat2` with opened directory handles and `RENAME_NOREPLACE`. A read-only top-level recovered folder may need temporary owner access for the rename. Recovery restores its mode immediately after publication and reports a warning if restoration fails.

Cancellation stops between copy chunks and leaves published folders in place. The app attempts to remove its temporary files and identifies the staging folder in the summary if cleanup fails. Abrupt process exit can leave a hidden `.mlr-recovery-*` folder, empty destination parent directories, or temporary owner permissions on a folder published just before exit. Later runs leave old staging folders alone. A filesystem call that is waiting for its drive can delay cancellation. These checks use live filesystem paths and metadata. Keep all three folders and their mount topology stable during recovery. Recovery provides no snapshot or durability guarantee against sudden power loss. Extended attributes, ACLs, and ownership are outside ordinary metadata preservation.

## Linux storage compatibility

Native recovery has been exercised on an internal ext4 volume, including case-distinct names, Unicode, spaces, ordinary modes and nanosecond modification timestamps. Recovery uses the destination driver's exclusive rename support. If the operation is unavailable, publication fails and recovery attempts to remove its staging directory. [Linux rename documentation](https://www.man7.org/linux/man-pages/man2/renameat2.2.html)

exFAT, FAT32 and NTFS recovery remain unverified. Comparison matches names by exact spelling. On a case-insensitive volume, a path flagged by comparison can already resolve to an existing folder at recovery time. Case aliases and destination filename restrictions can also block staging or publication. Recovery passes the original names to the destination driver, which may round timestamps or synthesize permissions from mount options. Metadata errors can stop the transfer.

- **exFAT** is case-insensitive and case-preserving. It restricts filename characters and uses different timestamp precision and permission handling from ext4. [exFAT specification](https://learn.microsoft.com/en-us/windows/win32/fileio/exfat-specification) · [Linux exFAT driver](https://www.kernel.org/doc/html/latest/filesystems/exfat.html)
- **FAT32** has a per-file limit of 4 GiB minus one byte. The Linux VFAT driver uses mount-level permission masks and has its own filename and timestamp handling. [Filesystem limits](https://learn.microsoft.com/en-us/windows/win32/fileio/filesystem-functionality-comparison/) · [Linux VFAT driver](https://www.kernel.org/doc/html/latest/filesystems/vfat.html)
- **NTFS** behavior depends on the driver and mount options. On Linux, the NTFS3 driver's `windows_names` option restricts characters, reserved names, and trailing dots and spaces. Exact mode and timestamp preservation and exclusive publication still need native testing. [Linux NTFS3 driver](https://www.kernel.org/doc/html/latest/filesystems/ntfs3.html)

## Linux Qt glyph fallback

On Zorin OS 18.1 with the normal system font configuration and cache, Chinese text caused a segmentation fault in both the visible Wayland app and a standalone font-metrics probe using PySide6 and Qt 6.10.1. Qt's Fontconfig fallback path called a charset lookup without checking whether the matched font pattern supplied charset metadata. Qt 6.11.3 includes the upstream guard for this case. [Upstream Qt fix](https://github.com/qt/qtbase/commit/80ddc8dee6a05cd619085e29fc21ff92c4b877a8)

The desktop prototype pins `PySide6-Essentials==6.11.3`. With this version and the normal font cache, the visible Wayland app rendered Latin, accented, Chinese, Japanese, and Korean folder names and recovered all five fictional folders. Each recovered file matched its source byte for byte and by SHA-256. The release was verified on Linux. macOS and Windows remain unverified with this version.
