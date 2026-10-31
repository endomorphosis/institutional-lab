# Publishing this prepared archive

No repository or release has been created by this preparation. Use only the intended **private** repository and your existing authenticated `git` / GitHub CLI (`gh`) environment. Do not paste credentials into files or chat. Do not add a license or fabricate historical authors/dates.

## Source

Extract the source ZIP into an empty directory. It contains tracked source files, not `.git` history or large release ZIPs. Check its separately supplied SHA-256 before extraction, then:

```sh
python3 tools/verify_snapshot.py
python3 tools/verify_v18_snapshot.py
# Run the documented checks if the required compiler and Lean 4.19.0 are installed:
(cd institutional_lab_v18 && make test)

git init -b main
git add .
# Uses your existing configured Git identity; configure your real identity if absent.
git commit -m "Archive completed Institutional Lab v0.18 and release provenance"
# Replace OWNER/REPO with the verified, intended existing private repository.
git remote add origin git@github.com:OWNER/REPO.git
git push -u origin main
```

Do not force-push into an existing repository. Verify the destination, visibility and remote commit before calling publication complete.

## Large release assets

The source ZIP deliberately omits **100 release artifacts, 3,197,488,182 bytes**. They remain separate deliverables. `history/RELEASE_ASSETS.json` lists exact filenames, sizes and SHA-256 hashes. Gather those files into one directory (subdirectories are allowed), preserving their filenames. The helper resolves by filename and requires exactly one match for each inventory item.

```sh
# Local-only validation and upload plan; default is DRY RUN (no network actions).
python3 tools/publish_release_assets.py --repo OWNER/REPO \
  --archive-directory /path/to/release-archives --tag research-archive-v0.18
```

If all hashes pass, first use your normal GitHub workflow to create a **draft release** for the intended commit and tag. The helper deliberately does not create repositories, commits, tags or releases, authenticate, alter visibility, or overwrite assets. Review the destination, then explicitly request uploads:

```sh
python3 tools/publish_release_assets.py --repo OWNER/REPO \
  --archive-directory /path/to/release-archives --tag research-archive-v0.18 --upload
```

Upload mode checks that the repository is private and the release is a draft. Existing assets must match name, byte size **and GitHub's SHA-256 digest**; mismatches or unavailable digests stop the operation rather than overwrite. Each new upload is checked against remote size and SHA-256 digest. Interrupted runs can be retried after inspecting the reported result. Keep the release draft until source and all assets have been reviewed; publishing the release is a separate explicit action.

The generated-project archives do not imply recovery of original user-chat attachments or the missing original v0.8 source freeze. See `history/COVERAGE.md` for those provenance boundaries.
