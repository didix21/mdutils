# Changelog

## [v1.9.2](https://github.com/didix21/mdutils/tree/v1.9.2) (2026-12-21)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.9.1...v1.9.2)

**Closed issues:**

- ci\(release\): support patch releases from maintenance branches [\#188](https://github.com/didix21/mdutils/issues/188)
- docs\(agents\): add AGENTS.md with instructions for AI coding agents [\#186](https://github.com/didix21/mdutils/issues/186)
- docs\(changelog\): v1.9.1 lists mdutils.ui features that were not implemented [\#182](https://github.com/didix21/mdutils/issues/182)
- ci\(release\): migrate the Release Drafter config off deprecated fields [\#181](https://github.com/didix21/mdutils/issues/181)
- ci: update actions that use deprecated Node.js versions [\#180](https://github.com/didix21/mdutils/issues/180)

**Merged pull requests:**

- ci\(release\): support patch releases from maintenance branches [\#189](https://github.com/didix21/mdutils/pull/189) ([didix21](https://github.com/didix21))
- docs\(agents\): add AGENTS.md with instructions for AI coding agents [\#187](https://github.com/didix21/mdutils/pull/187) ([didix21](https://github.com/didix21))
- docs\(changelog\): remove mdutils.ui features that are not in v1.9.1 [\#185](https://github.com/didix21/mdutils/pull/185) ([didix21](https://github.com/didix21))
- ci: update actions that use deprecated Node.js versions [\#184](https://github.com/didix21/mdutils/pull/184) ([didix21](https://github.com/didix21))
- ci\(release\): migrate the Release Drafter config off deprecated fields [\#183](https://github.com/didix21/mdutils/pull/183) ([didix21](https://github.com/didix21))

## [v1.9.1](https://github.com/didix21/mdutils/tree/v1.9.1) (2026-12-17)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.9.0...v1.9.1)

**Fixed bugs:**

- fix\(toc\): duplicate anchors ignore the title, the TOC header and unlisted headers [\#175](https://github.com/didix21/mdutils/issues/175)
- fix\(fileutils\): append\_after\_second\_line corrupts files with Windows line endings [\#165](https://github.com/didix21/mdutils/issues/165)
- fix\(mdutils\): markers that are never filled in end up in the output [\#146](https://github.com/didix21/mdutils/issues/146)
- fix\(links\): reusing a reference tag for a different URL is silently ignored [\#145](https://github.com/didix21/mdutils/issues/145)
- fix\(table\): newlines in cells break the table [\#144](https://github.com/didix21/mdutils/issues/144)
- fix\(lists\): checkbox items starting with "x" are checked and lose their first letter [\#143](https://github.com/didix21/mdutils/issues/143)
- fix\(header\): header\_anchor drops or doubles '\#' in custom links [\#142](https://github.com/didix21/mdutils/issues/142)
- fix\(toc\): GitHub-style anchors for non-ASCII and duplicate headers [\#141](https://github.com/didix21/mdutils/issues/141)
- fix\(toc\): GitHub-style anchors for non-ASCII and duplicate headers [\#173](https://github.com/didix21/mdutils/pull/173) ([alphan3231](https://github.com/alphan3231))
- fix\(lists\): only treat "x " prefix as checked in MDCheckbox [\#164](https://github.com/didix21/mdutils/pull/164) ([Kadafimuamar](https://github.com/Kadafimuamar))
- fix\(table\): keep multiline cells on a single Markdown row [\#158](https://github.com/didix21/mdutils/pull/158) ([Surgoz](https://github.com/Surgoz))
- fix\(toc\): count the title, the TOC header and unlisted headers when numbering anchors [\#176](https://github.com/didix21/mdutils/pull/176) ([didix21](https://github.com/didix21))
- fix\(mdutils\): warn about markers that are never filled in [\#174](https://github.com/didix21/mdutils/pull/174) ([alphan3231](https://github.com/alphan3231))
- fix\(fileutils\): keep line endings in append\_after\_second\_line [\#172](https://github.com/didix21/mdutils/pull/172) ([alphan3231](https://github.com/alphan3231))
- fix\(links\): warn when a reference tag is reused for a different link [\#169](https://github.com/didix21/mdutils/pull/169) ([Beehtrix](https://github.com/Beehtrix))
- fix\(header\): give custom header\_anchor links a single leading '\#' [\#166](https://github.com/didix21/mdutils/pull/166) ([Kadafimuamar](https://github.com/Kadafimuamar))
- fix\(textutils\): code spans and code blocks that contain backticks [\#138](https://github.com/didix21/mdutils/pull/138) ([bryanlundberg](https://github.com/bryanlundberg))

**Closed issues:**

- docs\(contributing\): document the automated release process [\#178](https://github.com/didix21/mdutils/issues/178)
- build\(setup\): hard-coded package list leaves new subpackages out of the wheel [\#170](https://github.com/didix21/mdutils/issues/170)
- ci\(labeler\): labeler fails on PRs from forks [\#139](https://github.com/didix21/mdutils/issues/139)
- ci\(labeler\): label ci/ branches as maintenance [\#167](https://github.com/didix21/mdutils/issues/167)
- ci: run doctests and fix the broken ones [\#147](https://github.com/didix21/mdutils/issues/147)

**Merged pull requests:**

- ci\(labeler\): run on pull\_request\_target so fork PRs get labeled [\#140](https://github.com/didix21/mdutils/pull/140) ([didix21](https://github.com/didix21))
- docs\(contributing\): document the automated release process [\#179](https://github.com/didix21/mdutils/pull/179) ([didix21](https://github.com/didix21))
- ci\(tests\): run doctests and fix the broken ones [\#177](https://github.com/didix21/mdutils/pull/177) ([didix21](https://github.com/didix21))
- build\(setup\): discover packages with find\_packages [\#171](https://github.com/didix21/mdutils/pull/171) ([didix21](https://github.com/didix21))
- ci\(labeler\): label ci/ branches as maintenance [\#168](https://github.com/didix21/mdutils/pull/168) ([didix21](https://github.com/didix21))

## [v1.9.0](https://github.com/didix21/mdutils/tree/v1.9.0) (2026-12-13)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.8.1...v1.9.0)

**Implemented enhancements:**

- Add py.typed to source folder [\#115](https://github.com/didix21/mdutils/issues/115)
- feat\(typing\): ship py.typed marker so type checkers use inline annotations [\#133](https://github.com/didix21/mdutils/pull/133) ([didix21](https://github.com/didix21))

**Fixed bugs:**

- fix\(text\): new\_paragraph align ignores left/right and breaks tables [\#128](https://github.com/didix21/mdutils/issues/128)
- fix\(lists\): items starting with -, + or \* are treated as already marked [\#120](https://github.com/didix21/mdutils/issues/120)
- Only center alignment of markdown table [\#104](https://github.com/didix21/mdutils/issues/104)
- Can't make list of numbers [\#96](https://github.com/didix21/mdutils/issues/96)
- blank lines at the beginning of a file [\#95](https://github.com/didix21/mdutils/issues/95)
- Cannot create a file with a single header at level 2 \(without having a level 1\) [\#69](https://github.com/didix21/mdutils/issues/69)
- fix\(mdutils\): consistent return values for list methods and static new\_inline\_link \(\#67\) [\#137](https://github.com/didix21/mdutils/pull/137) ([didix21](https://github.com/didix21))
- fix\(toc\): support headers that skip levels in the table of contents [\#132](https://github.com/didix21/mdutils/pull/132) ([didix21](https://github.com/didix21))
- fix\(mdutils\): strip leading blank lines from generated markdown [\#131](https://github.com/didix21/mdutils/pull/131) ([didix21](https://github.com/didix21))
- fix\(text\): align new\_paragraph content with a block-level div [\#129](https://github.com/didix21/mdutils/pull/129) ([didix21](https://github.com/didix21))
- fix\(lists\): require whitespace after list markers [\#121](https://github.com/didix21/mdutils/pull/121) ([didix21](https://github.com/didix21))
- Preserve list markers on version strings \(\#96\) [\#119](https://github.com/didix21/mdutils/pull/119) ([felix-windsor](https://github.com/felix-windsor))

**Closed issues:**

- ci\(labeler\): use default labeler.yml config path [\#135](https://github.com/didix21/mdutils/issues/135)
- ci: move workflow actions off Node.js 20 [\#126](https://github.com/didix21/mdutils/issues/126)
- docs\(contributing\): document branch naming and Conventional Commits [\#124](https://github.com/didix21/mdutils/issues/124)
- ci: PR Labeler stuck in queue because ubuntu-20.04 runner was retired [\#122](https://github.com/didix21/mdutils/issues/122)
- Add flake8 check on github actions [\#87](https://github.com/didix21/mdutils/issues/87)

**Merged pull requests:**

- ci\(labeler\): rename config to default labeler.yml [\#136](https://github.com/didix21/mdutils/pull/136) ([didix21](https://github.com/didix21))
- ci\(lint\): add flake8 check to GitHub Actions [\#134](https://github.com/didix21/mdutils/pull/134) ([didix21](https://github.com/didix21))
- ci: move PR labeler and release drafter to Node 24 actions [\#127](https://github.com/didix21/mdutils/pull/127) ([didix21](https://github.com/didix21))
- docs\(contributing\): document branch naming and Conventional Commits [\#125](https://github.com/didix21/mdutils/pull/125) ([didix21](https://github.com/didix21))
- ci: run PR labeler on ubuntu-latest with action v5 [\#123](https://github.com/didix21/mdutils/pull/123) ([didix21](https://github.com/didix21))

## [v1.8.1](https://github.com/didix21/mdutils/tree/v1.8.1) (2025-10-18)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.8.0...v1.8.1)

**Implemented enhancements:**

- Generate tables from 2D string arrays [\#114](https://github.com/didix21/mdutils/pull/114) ([skelsec](https://github.com/skelsec))

**Fixed bugs:**

- Text starting with `**` \(bold\) breaks `new_list` method [\#116](https://github.com/didix21/mdutils/issues/116)
- fix: Text starting with \*\* \(bold\) breaks new\_list method [\#117](https://github.com/didix21/mdutils/pull/117) ([didix21](https://github.com/didix21))

**Merged pull requests:**

- build and publish wheel [\#113](https://github.com/didix21/mdutils/pull/113) ([dimbleby](https://github.com/dimbleby))

## [v1.8.0](https://github.com/didix21/mdutils/tree/v1.8.0) (2025-07-10)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.7.0...v1.8.0)

## [v1.7.0](https://github.com/didix21/mdutils/tree/v1.7.0) (2025-06-05)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.6.0...v1.7.0)

**Implemented enhancements:**

- Enable specifying title header style, default being setext [\#112](https://github.com/didix21/mdutils/pull/112) ([tonur](https://github.com/tonur))
- Refactor Header [\#94](https://github.com/didix21/mdutils/pull/94) ([didix21](https://github.com/didix21))

**Fixed bugs:**

- Cannot specify style of title, so the style of the first header is always "setext" even though the default style of other headers is "atx" [\#111](https://github.com/didix21/mdutils/issues/111)
- fix: add IDE support for List argument of text\_align in new\_table [\#109](https://github.com/didix21/mdutils/pull/109) ([natebwangsut](https://github.com/natebwangsut))
- Remove extra spaces added by new\_line\(\) [\#103](https://github.com/didix21/mdutils/pull/103) ([bbodenmiller](https://github.com/bbodenmiller))

**Closed issues:**

- Fix example for example provided [\#106](https://github.com/didix21/mdutils/issues/106)
- README.md Broken examples in Create Links section [\#105](https://github.com/didix21/mdutils/issues/105)
- . [\#102](https://github.com/didix21/mdutils/issues/102)
- Clarifying documentation around MdUtils filename param [\#98](https://github.com/didix21/mdutils/issues/98)
- Implement automated releases [\#88](https://github.com/didix21/mdutils/issues/88)

**Merged pull requests:**

- Update codecov github action and add analytics [\#110](https://github.com/didix21/mdutils/pull/110) ([didix21](https://github.com/didix21))
- GH-105: README.md Broken examples in Create Links section [\#108](https://github.com/didix21/mdutils/pull/108) ([didix21](https://github.com/didix21))
- GH-106: Fix example for example provided [\#107](https://github.com/didix21/mdutils/pull/107) ([didix21](https://github.com/didix21))
- Update documentation for MdUtils filename param [\#99](https://github.com/didix21/mdutils/pull/99) ([3sbwya](https://github.com/3sbwya))
- GH-88: Automate release candidate [\#97](https://github.com/didix21/mdutils/pull/97) ([didix21](https://github.com/didix21))

## [v1.6.0](https://github.com/didix21/mdutils/tree/v1.6.0) (2023-04-29)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.5.1...v1.6.0)

**Implemented enhancements:**

- DEPRECATION on setup.py [\#80](https://github.com/didix21/mdutils/issues/80)
- Code adherence to PEP 8 [\#46](https://github.com/didix21/mdutils/issues/46)
- GH-80: Support poetry build system [\#93](https://github.com/didix21/mdutils/pull/93) ([didix21](https://github.com/didix21))
- GH-84: Add types to mdutils methods [\#85](https://github.com/didix21/mdutils/pull/85) ([didix21](https://github.com/didix21))

**Fixed bugs:**

- DeprecationWarning with Python 3.11 [\#90](https://github.com/didix21/mdutils/issues/90)

**Closed issues:**

- Add types on mdutils methods [\#84](https://github.com/didix21/mdutils/issues/84)

**Merged pull requests:**

- GH-90: Avoid warning on python 3.11 [\#92](https://github.com/didix21/mdutils/pull/92) ([didix21](https://github.com/didix21))
- Fix build badge [\#91](https://github.com/didix21/mdutils/pull/91) ([didix21](https://github.com/didix21))
- GH-46: Add flake8 config [\#86](https://github.com/didix21/mdutils/pull/86) ([didix21](https://github.com/didix21))

## [v1.5.1](https://github.com/didix21/mdutils/tree/v1.5.1) (2023-03-11)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.5.0...v1.5.1)

**Fixed bugs:**

- MarkDownFile not accepting absolute file path anymore [\#81](https://github.com/didix21/mdutils/issues/81)
- Fix \#81: Absolute path are broken [\#83](https://github.com/didix21/mdutils/pull/83) ([didix21](https://github.com/didix21))

## [v1.5.0](https://github.com/didix21/mdutils/tree/v1.5.0) (2023-02-11)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.4.0...v1.5.0)

**Implemented enhancements:**

- Introduce `header_id` as parameter for headers [\#78](https://github.com/didix21/mdutils/pull/78) ([kieferro](https://github.com/kieferro))

**Fixed bugs:**

- converting html tables to markdown creates unusable tables [\#73](https://github.com/didix21/mdutils/issues/73)

**Closed issues:**

- Add Id to header [\#77](https://github.com/didix21/mdutils/issues/77)
- mkreports package [\#71](https://github.com/didix21/mdutils/issues/71)

**Merged pull requests:**

- Update setup-python version [\#79](https://github.com/didix21/mdutils/pull/79) ([didix21](https://github.com/didix21))
- Modify tests to fix flakiness [\#76](https://github.com/didix21/mdutils/pull/76) ([blazyy](https://github.com/blazyy))
- Fix typos in README [\#75](https://github.com/didix21/mdutils/pull/75) ([kieferro](https://github.com/kieferro))

## [v1.4.0](https://github.com/didix21/mdutils/tree/v1.4.0) (2022-05-31)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.3.1...v1.4.0)

**Implemented enhancements:**

- Add fontsize increase option for Paragraph [\#54](https://github.com/didix21/mdutils/issues/54)
- Added `get_md_text` method to `MdUtils` class. [\#61](https://github.com/didix21/mdutils/pull/61) ([Patitotective](https://github.com/Patitotective))

**Fixed bugs:**

- Unwanted line break in link url breaks the link [\#70](https://github.com/didix21/mdutils/issues/70)
- Varying Title level leads to IndexError in \_\_add\_new\_item\_table\_of\_content [\#68](https://github.com/didix21/mdutils/issues/68)
- GH-70, GH-73: fix unwanted link and table breaks [\#74](https://github.com/didix21/mdutils/pull/74) ([didix21](https://github.com/didix21))
- Escape "|" in Table.create\_table [\#63](https://github.com/didix21/mdutils/pull/63) ([jaredliw](https://github.com/jaredliw))

**Closed issues:**

- travis-ci.org is ceased and tests are not running [\#62](https://github.com/didix21/mdutils/issues/62)

**Merged pull requests:**

- Import coverage to codecov [\#66](https://github.com/didix21/mdutils/pull/66) ([didix21](https://github.com/didix21))
- 62: Move test workflow from travis to github actions [\#65](https://github.com/didix21/mdutils/pull/65) ([didix21](https://github.com/didix21))

## [v1.3.1](https://github.com/didix21/mdutils/tree/v1.3.1) (2021-07-09)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.3.0...v1.3.1)

**Fixed bugs:**

- NameError: name 'create\_md\_file' is not define [\#50](https://github.com/didix21/mdutils/issues/50)
- Solve max text length [\#6](https://github.com/didix21/mdutils/issues/6)
- convert value to str before adding it to a char [\#56](https://github.com/didix21/mdutils/pull/56) ([anaskhl](https://github.com/anaskhl))

**Merged pull requests:**

- Add release drafter action [\#58](https://github.com/didix21/mdutils/pull/58) ([didix21](https://github.com/didix21))
- Add PR labeler action [\#57](https://github.com/didix21/mdutils/pull/57) ([didix21](https://github.com/didix21))
- Fix \#6: add option to wrap text on new lines, paragraphs and writes [\#53](https://github.com/didix21/mdutils/pull/53) ([mhmdkanj](https://github.com/mhmdkanj))
- make text\_align be a list not only str or None [\#47](https://github.com/didix21/mdutils/pull/47) ([sgsokol](https://github.com/sgsokol))

## [v1.3.0](https://github.com/didix21/mdutils/tree/v1.3.0) (2020-09-12)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.2.2...v1.3.0)

**Implemented enhancements:**

- Implement \#43 Allow table of contents to generate from arbitrary depth of headers [\#44](https://github.com/didix21/mdutils/pull/44) ([mythWizard](https://github.com/mythWizard))

**Fixed bugs:**

- Default text align for tables should use --- [\#42](https://github.com/didix21/mdutils/issues/42)
- Fix \#42 Default table's text\_align should be '---' [\#45](https://github.com/didix21/mdutils/pull/45) ([didix21](https://github.com/didix21))

**Closed issues:**

- Allow creation of Table of Contents with arbitrary depth [\#43](https://github.com/didix21/mdutils/issues/43)
- write file to specified path  [\#41](https://github.com/didix21/mdutils/issues/41)

## [v1.2.2](https://github.com/didix21/mdutils/tree/v1.2.2) (2020-06-21)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.2.1...v1.2.2)

**Implemented enhancements:**

- Add support for markdown lists [\#4](https://github.com/didix21/mdutils/issues/4)

**Fixed bugs:**

- Missing .md extension when filename has 'md' [\#37](https://github.com/didix21/mdutils/issues/37)
- Table of contents link does not work when headers contain special characters [\#36](https://github.com/didix21/mdutils/issues/36)
- Fix \#36: Delete special characters when creating toc links [\#40](https://github.com/didix21/mdutils/pull/40) ([didix21](https://github.com/didix21))
- Fix \#37: Add .md extension if name contains md word [\#39](https://github.com/didix21/mdutils/pull/39) ([didix21](https://github.com/didix21))

**Closed issues:**

- SyntaxError: invalid syntax [\#31](https://github.com/didix21/mdutils/issues/31)

**Merged pull requests:**

- Update issue templates [\#35](https://github.com/didix21/mdutils/pull/35) ([didix21](https://github.com/didix21))
- Create CODE\_OF\_CONDUCT.md [\#34](https://github.com/didix21/mdutils/pull/34) ([didix21](https://github.com/didix21))
- update Readme.md [\#32](https://github.com/didix21/mdutils/pull/32) ([Alexmod](https://github.com/Alexmod))

## [v1.2.1](https://github.com/didix21/mdutils/tree/v1.2.1) (2020-05-08)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.1.1...v1.2.1)

**Merged pull requests:**

- Add support list in markdown [\#30](https://github.com/didix21/mdutils/pull/30) ([didix21](https://github.com/didix21))

## [v1.1.1](https://github.com/didix21/mdutils/tree/v1.1.1) (2020-04-20)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.1.0...v1.1.1)

## [v1.1.0](https://github.com/didix21/mdutils/tree/v1.1.0) (2020-04-20)

[Full Changelog](https://github.com/didix21/mdutils/compare/v1.0.0...v1.1.0)

**Implemented enhancements:**

- Inline links [\#12](https://github.com/didix21/mdutils/issues/12)
- Create an Example [\#5](https://github.com/didix21/mdutils/issues/5)
- Add support for markdown images [\#3](https://github.com/didix21/mdutils/issues/3)
- Features to develop [\#2](https://github.com/didix21/mdutils/issues/2)

**Closed issues:**

- Add HTML for image support [\#28](https://github.com/didix21/mdutils/issues/28)
- Exclude IDE related files from project [\#24](https://github.com/didix21/mdutils/issues/24)
- how [\#23](https://github.com/didix21/mdutils/issues/23)
- Write to specified path? [\#22](https://github.com/didix21/mdutils/issues/22)
- TextUtils.text\_color adds an extra space [\#20](https://github.com/didix21/mdutils/issues/20)
- Reference-Style Links [\#14](https://github.com/didix21/mdutils/issues/14)

**Merged pull requests:**

- Add HTML for image support \#28 [\#29](https://github.com/didix21/mdutils/pull/29) ([didix21](https://github.com/didix21))
- Add support for markdown images \#3 [\#27](https://github.com/didix21/mdutils/pull/27) ([didix21](https://github.com/didix21))
- Add coveralls [\#26](https://github.com/didix21/mdutils/pull/26) ([arnsangra](https://github.com/arnsangra))
- Exclude ide files [\#25](https://github.com/didix21/mdutils/pull/25) ([arnsangra](https://github.com/arnsangra))
- FIX \#20: Delete TextUtils.text\_color\(\) extra spaces [\#21](https://github.com/didix21/mdutils/pull/21) ([didix21](https://github.com/didix21))

## [v1.0.0](https://github.com/didix21/mdutils/tree/v1.0.0) (2018-05-10)

[Full Changelog](https://github.com/didix21/mdutils/compare/b1ce055fdb9c07ca0f4c8e748be0321dcc996937...v1.0.0)

**Implemented enhancements:**

- Improve new\_header giving the option of not to include a header in the table of contents. [\#11](https://github.com/didix21/mdutils/issues/11)
- New method to add code [\#10](https://github.com/didix21/mdutils/issues/10)
- Improve write method: give format to text and place it with markers [\#9](https://github.com/didix21/mdutils/issues/9)

**Fixed bugs:**

- when add text as inline code with color doesn't work. [\#8](https://github.com/didix21/mdutils/issues/8)
- Solve line break on new\_line method [\#7](https://github.com/didix21/mdutils/issues/7)

**Merged pull requests:**

- Development [\#1](https://github.com/didix21/mdutils/pull/1) ([didix21](https://github.com/didix21))



\* *This Changelog was automatically generated by [github_changelog_generator](https://github.com/github-changelog-generator/github-changelog-generator)*
