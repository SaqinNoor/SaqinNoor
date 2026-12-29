# Subset fonts for the banner

These are tiny subsets embedded in `assets/banner.svg` so the banner looks the
same on every device (an SVG loaded as an image cannot fetch web fonts).

- `syne-800-subset.ttf`: Syne at weight 800, letters used in "SAQIN NOOR"
- `jetbrains-mono-500-subset.ttf`, `jetbrains-mono-700-subset.ttf`: JetBrains Mono at weights 500 and 700, uppercase, digits and punctuation used on the banner

Both families are licensed under the SIL Open Font License 1.1. Sources:
Google Fonts (`ofl/syne`, `ofl/jetbrainsmono`). Subset with `fontTools.subset`
after instancing the variable fonts with `fontTools.varLib.instancer`.
