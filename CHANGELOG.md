# Changelog

<a name="v1.5.2"></a>

## [3.17.3](https://github.com/Flagsmith/flagsmith-common/compare/v3.17.2...v3.17.3) (2026-12-29)


### Bug Fixes

* **logging:** Routine replica and thread messages flood INFO logs ([#319](https://github.com/Flagsmith/flagsmith-common/issues/319)) ([8fbeb54](https://github.com/Flagsmith/flagsmith-common/commit/8fbeb54bf056d2eb72c11babe0c92bf5176943c3))

## [3.17.2](https://github.com/Flagsmith/flagsmith-common/compare/v3.17.1...v3.17.2) (2026-12-23)


### CI

* Keep publish workflow working with a read-only default GITHUB_TOKEN ([#310](https://github.com/Flagsmith/flagsmith-common/issues/310)) ([66720dd](https://github.com/Flagsmith/flagsmith-common/commit/66720dd5c308c2f01cfbba0e56130f0b49a5a26c))
* Publish from a protected environment and pin actions ([#311](https://github.com/Flagsmith/flagsmith-common/issues/311)) ([ba87369](https://github.com/Flagsmith/flagsmith-common/commit/ba87369dbf4db340b25c6e3f2b37ae74de5087c2))


### Dependency Updates

* Update dependency django to v5.2.20 [SECURITY] ([#313](https://github.com/Flagsmith/flagsmith-common/issues/313)) ([07bbca2](https://github.com/Flagsmith/flagsmith-common/commit/07bbca2653dfeadf5b959d2179e0aadfcddda0f7))
* update dependency djangorestframework to v3.18.3 [security] ([#306](https://github.com/Flagsmith/flagsmith-common/issues/306)) ([b918394](https://github.com/Flagsmith/flagsmith-common/commit/b918394377d8f0f6992ba5cfafe3f3e21d5bb98e))
* Update dependency filelock to v4.3.0 [SECURITY] ([#312](https://github.com/Flagsmith/flagsmith-common/issues/312)) ([a7d54fc](https://github.com/Flagsmith/flagsmith-common/commit/a7d54fcaba2d4cc2310c0a60520706e96a242b8b))
* update dependency semver to v3.1.3 [security] ([#308](https://github.com/Flagsmith/flagsmith-common/issues/308)) ([0dda10f](https://github.com/Flagsmith/flagsmith-common/commit/0dda10f804203531be872e51c36023cc8a9d0d1c))
* Update dependency sqlparse to v0.6.1 [SECURITY] ([#316](https://github.com/Flagsmith/flagsmith-common/issues/316)) ([9690d1b](https://github.com/Flagsmith/flagsmith-common/commit/9690d1b87494cc354ff55017784ad56fb9075f2d))

## [3.17.1](https://github.com/Flagsmith/flagsmith-common/compare/v3.17.0...v3.17.1) (2026-11-30)


### CI

* pre-commit autoupdate ([#289](https://github.com/Flagsmith/flagsmith-common/issues/289)) ([e5edf7a](https://github.com/Flagsmith/flagsmith-common/commit/e5edf7acac1d6e1cfa7e0cddebc9918eccb35661))


### Bug Fixes

* **logging:** Send structlog exceptions to Sentry as exception events ([#301](https://github.com/Flagsmith/flagsmith-common/issues/301)) ([02151ac](https://github.com/Flagsmith/flagsmith-common/commit/02151ac94347d6c6f1d83e521fa354e3c61b68e4))
* **test-tools:** Register Flagsmith pytest markers ([#304](https://github.com/Flagsmith/flagsmith-common/issues/304)) ([28fc3c5](https://github.com/Flagsmith/flagsmith-common/commit/28fc3c5dd574a65c9b17ed8c5c21b655d180e573))

## [3.17.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.16.2...v3.17.0) (2026-11-20)


### Features

* **observability:** Bind request context and record routes for telemetry ([#299](https://github.com/Flagsmith/flagsmith-common/issues/299)) ([d571083](https://github.com/Flagsmith/flagsmith-common/commit/d571083fd108a4e8d6b22d895a52a0bf99a0742b))


### Bug Fixes

* **gunicorn:** Report routes as their OpenAPI schema paths ([#297](https://github.com/Flagsmith/flagsmith-common/issues/297)) ([33c0bcb](https://github.com/Flagsmith/flagsmith-common/commit/33c0bcb7102cf5d1b991dc7b8fe1855b0cb19fcd))
* **task-processor:** End task spans when an exception escapes ([#300](https://github.com/Flagsmith/flagsmith-common/issues/300)) ([b83708a](https://github.com/Flagsmith/flagsmith-common/commit/b83708a141230e38d3de04d3723a824c46763615))

## [3.16.2](https://github.com/Flagsmith/flagsmith-common/compare/v3.16.1...v3.16.2) (2026-11-19)


### Dependency Updates

* update dependency idna to v3.15 [security] ([#293](https://github.com/Flagsmith/flagsmith-common/issues/293)) ([3541aaf](https://github.com/Flagsmith/flagsmith-common/commit/3541aaf16d2e7e6bdec413c192a366ea2b3c5d73))
* update dependency marshmallow to v4.1.2 [security] ([#290](https://github.com/Flagsmith/flagsmith-common/issues/290)) ([7666da2](https://github.com/Flagsmith/flagsmith-common/commit/7666da2c0170e099ea2015cd1105de6f234a8995))
* update dependency python-dotenv to v1.2.2 [security] ([#291](https://github.com/Flagsmith/flagsmith-common/issues/291)) ([fee0833](https://github.com/Flagsmith/flagsmith-common/commit/fee08330635d4a758505fe2730069843200962c8))
* update dependency werkzeug to v3.1.9 [security] ([#292](https://github.com/Flagsmith/flagsmith-common/issues/292)) ([1055150](https://github.com/Flagsmith/flagsmith-common/commit/1055150037e48632ac67b98f84b7df8d651dc0a7))


### Bug Fixes

* **cli:** High CPU usage by the TCP healtcheck ([#288](https://github.com/Flagsmith/flagsmith-common/issues/288)) ([d10a45c](https://github.com/Flagsmith/flagsmith-common/commit/d10a45c61e81be379f6a005c39e2e2be0504f81a))


### Refactoring

* Remove CreateSegmentOverrideFeatureStateSerializer ([#296](https://github.com/Flagsmith/flagsmith-common/issues/296)) ([26f8a38](https://github.com/Flagsmith/flagsmith-common/commit/26f8a38a877ca89029eef85d8a1013122bf7cae8))

## [3.16.1](https://github.com/Flagsmith/flagsmith-common/compare/v3.16.0...v3.16.1) (2026-11-05)


### CI

* pre-commit autoupdate ([#270](https://github.com/Flagsmith/flagsmith-common/issues/270)) ([d844d26](https://github.com/Flagsmith/flagsmith-common/commit/d844d26549e16d2604d045bcaf2b651139418b5a))


### Dependency Updates

* update dependency opentelemetry-api to v1.45.1 [security] ([#281](https://github.com/Flagsmith/flagsmith-common/issues/281)) ([404e356](https://github.com/Flagsmith/flagsmith-common/commit/404e35689c8535a675d2d4d36fb598803a5ddaa1))
* update dependency setuptools to v84 [security] ([#282](https://github.com/Flagsmith/flagsmith-common/issues/282)) ([0d77b31](https://github.com/Flagsmith/flagsmith-common/commit/0d77b3164cb2aa914782f962b369c70e150718ab))

## [3.16.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.15.1...v3.16.0) (2026-10-13)


### Features

* **version:** expose `experimentation_enabled` in version info ([#278](https://github.com/Flagsmith/flagsmith-common/issues/278)) ([6436068](https://github.com/Flagsmith/flagsmith-common/commit/6436068a4b518bd4ba1a0a0c91ba016678211e42))

## [3.15.1](https://github.com/Flagsmith/flagsmith-common/compare/v3.15.0...v3.15.1) (2026-10-01)


### Bug Fixes

* **gunicorn:** respect `GUNICORN_KEEP_ALIVE` and `GUNICORN_CMD_ARGS` ([#275](https://github.com/Flagsmith/flagsmith-common/issues/275)) ([23751e9](https://github.com/Flagsmith/flagsmith-common/commit/23751e9270441c25f3c39df7a65fa4080540b6c2))

## [3.15.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.14.0...v3.15.0) (2026-09-15)


### Features

* **schemas:** add feature state `metadata` envelope ([#272](https://github.com/Flagsmith/flagsmith-common/issues/272)) ([26eeade](https://github.com/Flagsmith/flagsmith-common/commit/26eeade6906d56d3eb23830e6fdcb7953351f8f4))

## [3.14.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.13.2...v3.14.0) (2026-09-04)


### Features

* **schemas:** declare system_traits and dashboard_alias on the Identity document ([#271](https://github.com/Flagsmith/flagsmith-common/issues/271)) ([94d3a55](https://github.com/Flagsmith/flagsmith-common/commit/94d3a556c96c84dbf87b7d438090336337b1e5f9))


### Bug Fixes

* close database connections after threaded tasks ([#265](https://github.com/Flagsmith/flagsmith-common/issues/265)) ([65ae7db](https://github.com/Flagsmith/flagsmith-common/commit/65ae7db9369f50ccb2c8065440836dfbe81ab74a))

## [3.13.2](https://github.com/Flagsmith/flagsmith-common/compare/v3.13.1...v3.13.2) (2026-08-28)


### Dependency Updates

* Bump sqlparse to 0.6.0 ([#266](https://github.com/Flagsmith/flagsmith-common/issues/266)) ([5170741](https://github.com/Flagsmith/flagsmith-common/commit/51707415c0b822e495e66236a939cc12f246f730))
* update dependency django to v5.2.17 [security] ([#263](https://github.com/Flagsmith/flagsmith-common/issues/263)) ([3d4ae9d](https://github.com/Flagsmith/flagsmith-common/commit/3d4ae9d42a3d37592ba39bb35d824a15d931efb0))

## [3.13.1](https://github.com/Flagsmith/flagsmith-common/compare/v3.13.0...v3.13.1) (2026-08-19)


### Bug Fixes

* **schemas:** First evaluation never reported for compressed environment documents ([#261](https://github.com/Flagsmith/flagsmith-common/issues/261)) ([95d4133](https://github.com/Flagsmith/flagsmith-common/commit/95d4133e6522fe1ffc263e664f5136014ba64642))

## [3.13.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.12.1...v3.13.0) (2026-08-06)


### Features

* **schemas:** Add `V1Flag.variant`, `V1Flag.reason` ([#259](https://github.com/Flagsmith/flagsmith-common/issues/259)) ([efda6c0](https://github.com/Flagsmith/flagsmith-common/commit/efda6c07ed0e837aac44f9e0d0e5ade265549938))

## [3.12.1](https://github.com/Flagsmith/flagsmith-common/compare/v3.12.0...v3.12.1) (2026-07-30)


### Dependency Updates

* bump pyjwt to 2.13.0 [security] ([#255](https://github.com/Flagsmith/flagsmith-common/issues/255)) ([f4e7836](https://github.com/Flagsmith/flagsmith-common/commit/f4e78369c0b8c1e299c0cb452f1b756726c9ef1d))


### Bug Fixes

* **Task processor:** Task processor silently fails every task when started with run-task-processor ([#258](https://github.com/Flagsmith/flagsmith-common/issues/258)) ([904555e](https://github.com/Flagsmith/flagsmith-common/commit/904555e2e54fd0d53087c473f52389db18dfdf71))

## [3.12.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.11.0...v3.12.0) (2026-07-14)


### CI

* pre-commit autoupdate ([#246](https://github.com/Flagsmith/flagsmith-common/issues/246)) ([3eef218](https://github.com/Flagsmith/flagsmith-common/commit/3eef2183d744acca209d6d577f340581c88b5a53))


### Dependency Updates

* update dependency django to v5.2.16 [security] ([#248](https://github.com/Flagsmith/flagsmith-common/issues/248)) ([a745090](https://github.com/Flagsmith/flagsmith-common/commit/a745090719af0e31df57f1a9cb76ea2d97c96ed9))
* update dependency setuptools to v83 [security] ([#251](https://github.com/Flagsmith/flagsmith-common/issues/251)) ([6fd5017](https://github.com/Flagsmith/flagsmith-common/commit/6fd5017801c2f81c40b714519de79fdd21989ac6))


### Features

* **otel:** Add OTLP/gRPC export support ([#247](https://github.com/Flagsmith/flagsmith-common/issues/247)) ([45b08b4](https://github.com/Flagsmith/flagsmith-common/commit/45b08b4a40465201bb59fb11a4284a3ce8be864f))

## [3.11.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.10.1...v3.11.0) (2026-07-03)


### CI

* pre-commit autoupdate ([#241](https://github.com/Flagsmith/flagsmith-common/issues/241)) ([24736cc](https://github.com/Flagsmith/flagsmith-common/commit/24736cc0859eef32beecc117c188266bce8a8051))


### Dependency Updates

* Update pygments 2.19.2 -&gt; 2.20.0 ([#244](https://github.com/Flagsmith/flagsmith-common/issues/244)) ([4c04ff4](https://github.com/Flagsmith/flagsmith-common/commit/4c04ff4187932a73693b0c1175a064253712fe79))


### Features

* **cli:** Composite startup verbs for the flagsmith entrypoint ([#240](https://github.com/Flagsmith/flagsmith-common/issues/240)) ([b2f15c2](https://github.com/Flagsmith/flagsmith-common/commit/b2f15c27eb11be12ee210b433644dd551dbfea5f))

## [3.10.1](https://github.com/Flagsmith/flagsmith-common/compare/v3.10.0...v3.10.1) (2026-06-30)


### CI

* pre-commit autoupdate ([#227](https://github.com/Flagsmith/flagsmith-common/issues/227)) ([e35609b](https://github.com/Flagsmith/flagsmith-common/commit/e35609b4591ba73bd194e07d9e757f5001f0600e))
* **renovate:** only security ([#236](https://github.com/Flagsmith/flagsmith-common/issues/236)) ([9b49700](https://github.com/Flagsmith/flagsmith-common/commit/9b49700b3f500387efc707c6b1b3ae0a9f1ffcd5))


### Dependency Updates

* update dependency dj-database-url to v3 ([#138](https://github.com/Flagsmith/flagsmith-common/issues/138)) ([c76817c](https://github.com/Flagsmith/flagsmith-common/commit/c76817c91011f43e94fca40085e1b97357107066))
* update dependency django to v5.2.15 [security] ([#237](https://github.com/Flagsmith/flagsmith-common/issues/237)) ([07607e1](https://github.com/Flagsmith/flagsmith-common/commit/07607e167d1fda3aa9cf73a6223fef91ffb4efcb))
* update dependency pyfakefs to v6 ([#147](https://github.com/Flagsmith/flagsmith-common/issues/147)) ([aaf47e3](https://github.com/Flagsmith/flagsmith-common/commit/aaf47e3a02277317f2f11ca16587a276fe4b62a9))
* update dependency pytest-cov to v7 ([#142](https://github.com/Flagsmith/flagsmith-common/issues/142)) ([08fb5a6](https://github.com/Flagsmith/flagsmith-common/commit/08fb5a6a3c0fdda2ef851550176332f4a77b50a0))
* update github artifact actions (major) ([#144](https://github.com/Flagsmith/flagsmith-common/issues/144)) ([a45cc6e](https://github.com/Flagsmith/flagsmith-common/commit/a45cc6ed31d6f5e009a5f6c1e9ca263c5b3331d4))
* update postgres docker tag to v15.18 ([#228](https://github.com/Flagsmith/flagsmith-common/issues/228)) ([18f4d55](https://github.com/Flagsmith/flagsmith-common/commit/18f4d5532f53b2f7962574137c6ea685b9f99933))


### Bug Fixes

* **deps:** bump urllib3 to 2.7.0 [security] ([#238](https://github.com/Flagsmith/flagsmith-common/issues/238)) ([819921a](https://github.com/Flagsmith/flagsmith-common/commit/819921aedd358246c66659e138a819d284fb269f))
* **schemas:** preserve multivariate option key in DynamoDB document ([#242](https://github.com/Flagsmith/flagsmith-common/issues/242)) ([cb4c786](https://github.com/Flagsmith/flagsmith-common/commit/cb4c78682197d6b7ed520746aff0a3c079fcfd24))
* **Telemetry:** Improve baggage relay tests ([#231](https://github.com/Flagsmith/flagsmith-common/issues/231)) ([f5a022b](https://github.com/Flagsmith/flagsmith-common/commit/f5a022b7a42cbf66665aca009456102aa669c841))

## [3.10.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.9.1...v3.10.0) (2026-06-04)


### Features

* Django-free structlog to OTel integration via otel extra ([#229](https://github.com/Flagsmith/flagsmith-common/issues/229)) ([01b8ed7](https://github.com/Flagsmith/flagsmith-common/commit/01b8ed7bee88580bb7856ceff740db65ba4ece07))

## [3.9.1](https://github.com/Flagsmith/flagsmith-common/compare/v3.9.0...v3.9.1) (2026-05-11)


### CI

* pre-commit autoupdate ([#217](https://github.com/Flagsmith/flagsmith-common/issues/217)) ([4142b3a](https://github.com/Flagsmith/flagsmith-common/commit/4142b3a26654c206994404c60fbf41c11249369d))


### Dependency Updates

* update dependency django to v5.2.14 [security] ([#223](https://github.com/Flagsmith/flagsmith-common/issues/223)) ([de305e4](https://github.com/Flagsmith/flagsmith-common/commit/de305e469074796e417a37e0587be7eb89bb2b6f))


### Bug Fixes

* **test_tools:** Reset unlabeled metrics in `assert_metric` ([#224](https://github.com/Flagsmith/flagsmith-common/issues/224)) ([8a53e67](https://github.com/Flagsmith/flagsmith-common/commit/8a53e67e984522b1d525e79c5258246bf894f935))

## [3.9.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.8.2...v3.9.0) (2026-05-01)


### CI

* pre-commit autoupdate ([#212](https://github.com/Flagsmith/flagsmith-common/issues/212)) ([2a28cc8](https://github.com/Flagsmith/flagsmith-common/commit/2a28cc8e86c0ddbe8223994f0325e35d83ff9699))


### Dependency Updates

* update dependency environs to v15 ([#209](https://github.com/Flagsmith/flagsmith-common/issues/209)) ([273d3ad](https://github.com/Flagsmith/flagsmith-common/commit/273d3ade4cc4c96d977f832d738d19b016800aec))


### Features

* auto-disable recurring task after 4 consecutive failures ([#221](https://github.com/Flagsmith/flagsmith-common/issues/221)) ([8fe9ea3](https://github.com/Flagsmith/flagsmith-common/commit/8fe9ea34eadd335ad6cca5882c61a1d0ebba52eb))
* persist RecurringTaskRun before run and reconcile abandoned rows ([#219](https://github.com/Flagsmith/flagsmith-common/issues/219)) ([7746773](https://github.com/Flagsmith/flagsmith-common/commit/7746773c809e7ed7a824b42dcf15ea0652a9fb87))


### Refactoring

* simplify run_recurring_tasks for single-task processing ([#218](https://github.com/Flagsmith/flagsmith-common/issues/218)) ([fdfd22b](https://github.com/Flagsmith/flagsmith-common/commit/fdfd22b10aee952a6cb142d4313bfc5f0ff0c7aa))

## [3.8.2](https://github.com/Flagsmith/flagsmith-common/compare/v3.8.1...v3.8.2) (2026-04-20)


### Refactoring

* Strip site-specific framing from docgen templates ([#210](https://github.com/Flagsmith/flagsmith-common/issues/210)) ([d45af91](https://github.com/Flagsmith/flagsmith-common/commit/d45af91617b5fda8526dae00fe8091b66f54bf41))

## [3.8.1](https://github.com/Flagsmith/flagsmith-common/compare/v3.8.0...v3.8.1) (2026-04-20)


### Dependency Updates

* update codecov/codecov-action action to v6 ([#205](https://github.com/Flagsmith/flagsmith-common/issues/205)) ([cf2643f](https://github.com/Flagsmith/flagsmith-common/commit/cf2643f4d25707e3768c1b71745cb661b551f226))
* update dependency pytest to v9 [security] ([#200](https://github.com/Flagsmith/flagsmith-common/issues/200)) ([5efe151](https://github.com/Flagsmith/flagsmith-common/commit/5efe1513b1263c92e663590d8eaacf984619716c))
* update postgres docker tag to v15.17 ([#176](https://github.com/Flagsmith/flagsmith-common/issues/176)) ([fce8370](https://github.com/Flagsmith/flagsmith-common/commit/fce83701c73edec117360ed8eb3be4335c60c06c))


### Bug Fixes

* **OTel:** Сatalogue event names don't match OTel's normalised form ([5c948bb](https://github.com/Flagsmith/flagsmith-common/commit/5c948bbe5602470fc2271ea48dc634e9c54d926e))

## [3.8.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.7.0...v3.8.0) (2026-04-20)


### CI

* pre-commit autoupdate ([#199](https://github.com/Flagsmith/flagsmith-common/issues/199)) ([49a9f73](https://github.com/Flagsmith/flagsmith-common/commit/49a9f73c7070111ad06950a80f6dc5ac11301a14))


### Features

* **OTel:** Scaffold a backend event catalogue ([#202](https://github.com/Flagsmith/flagsmith-common/issues/202)) ([9527a72](https://github.com/Flagsmith/flagsmith-common/commit/9527a72a7ece4a5d9010b559bd482591552a7b51))

## [3.7.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.6.1...v3.7.0) (2026-04-13)


### CI

* pre-commit autoupdate ([#194](https://github.com/Flagsmith/flagsmith-common/issues/194)) ([1256e87](https://github.com/Flagsmith/flagsmith-common/commit/1256e87609bb18cf6cdee55d5507c3d89cc09297))


### Dependency Updates

* update dependency django to v5.2.13 [security] ([#196](https://github.com/Flagsmith/flagsmith-common/issues/196)) ([0e18547](https://github.com/Flagsmith/flagsmith-common/commit/0e18547a958e1d8773f90cd692ca7005873fc6a4))


### Features

* OTel: Task Processor ([#197](https://github.com/Flagsmith/flagsmith-common/issues/197)) ([ef4df55](https://github.com/Flagsmith/flagsmith-common/commit/ef4df553028c5bceaddf97a569a3b1bc05f0151d))

## [3.6.1](https://github.com/Flagsmith/flagsmith-common/compare/v3.6.0...v3.6.1) (2026-04-06)


### Bug Fixes

* DjangoInstrumentor poisons settings when OTEL_EXPORTER_OTLP_ENDPOINT is set ([#192](https://github.com/Flagsmith/flagsmith-common/issues/192)) ([404031a](https://github.com/Flagsmith/flagsmith-common/commit/404031ada2e30ac4ada0693cad1b36e43e6dd674)), closes [#191](https://github.com/Flagsmith/flagsmith-common/issues/191)

## [3.6.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.5.0...v3.6.0) (2026-04-01)


### CI

* pre-commit autoupdate ([#187](https://github.com/Flagsmith/flagsmith-common/issues/187)) ([275cf59](https://github.com/Flagsmith/flagsmith-common/commit/275cf59f232e24d9d16b63cfb2fc06ae85906982))


### Features

* Integrate OpenTelemetry ([#189](https://github.com/Flagsmith/flagsmith-common/issues/189)) ([2134b53](https://github.com/Flagsmith/flagsmith-common/commit/2134b53afcd26bb6d5bcc729bfa1ce068cbda0cb))

## [3.5.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.4.0...v3.5.0) (2026-03-30)


### CI

* pre-commit autoupdate ([#180](https://github.com/Flagsmith/flagsmith-common/issues/180)) ([63b850d](https://github.com/Flagsmith/flagsmith-common/commit/63b850d481e59119956bb41b03ecfe5835c15269))


### Features

* Centralize logging setup with structlog integration ([#179](https://github.com/Flagsmith/flagsmith-common/issues/179)) ([2e0459d](https://github.com/Flagsmith/flagsmith-common/commit/2e0459d6f7df4a849d7b04c2651ce682c1177e5f))


### Bug Fixes

* Noise in tracebacks ([#181](https://github.com/Flagsmith/flagsmith-common/issues/181)) ([7c65cd9](https://github.com/Flagsmith/flagsmith-common/commit/7c65cd94c046e619c624b788434e2f6fd0d1a96d))
* Remove unused logging code ([#186](https://github.com/Flagsmith/flagsmith-common/issues/186)) ([9539d4f](https://github.com/Flagsmith/flagsmith-common/commit/9539d4f0b0876c03c9af3d15671dfc1951801365))

## [3.4.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.3.0...v3.4.0) (2026-03-12)


### CI

* pre-commit autoupdate ([#165](https://github.com/Flagsmith/flagsmith-common/issues/165)) ([2b1a0dc](https://github.com/Flagsmith/flagsmith-common/commit/2b1a0dc348b20af364d4abd867d51cadd913307d))
* pre-commit autoupdate ([#167](https://github.com/Flagsmith/flagsmith-common/issues/167)) ([589294b](https://github.com/Flagsmith/flagsmith-common/commit/589294b044a93d1b48ec9bf275abeb613e9124df))


### Dependency Updates

* update dependency django to v5.2.11 [security] ([#168](https://github.com/Flagsmith/flagsmith-common/issues/168)) ([c71c67a](https://github.com/Flagsmith/flagsmith-common/commit/c71c67a0741fe1679a13cd5f349801c23c1da74b))
* update dependency django to v5.2.12 [security] ([#175](https://github.com/Flagsmith/flagsmith-common/issues/175)) ([8535029](https://github.com/Flagsmith/flagsmith-common/commit/85350293e32b7701f8d265dd9a7f8ea6e3f60dcf))


### Docs

* Clarify `allow_client_traits` behaviour ([#173](https://github.com/Flagsmith/flagsmith-common/issues/173)) ([c591ade](https://github.com/Flagsmith/flagsmith-common/commit/c591ade482ab02017bc094a99f8cfa3504383b59))


### Features

* Add `flagsmith-lint-tests` and fix all violations ([#178](https://github.com/Flagsmith/flagsmith-common/issues/178)) ([d043589](https://github.com/Flagsmith/flagsmith-common/commit/d04358910b4858ddd44cab1c2e8712d5a413ac16))
* Add created_date to EnvironmentV2IdentityOverride ([#177](https://github.com/Flagsmith/flagsmith-common/issues/177)) ([6087134](https://github.com/Flagsmith/flagsmith-common/commit/60871347d0a27dc24fa93324e7a06fa2abcf7ca1))

## [3.3.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.2.1...v3.3.0) (2026-01-20)


### CI

* pre-commit autoupdate ([#146](https://github.com/Flagsmith/flagsmith-common/issues/146)) ([e906002](https://github.com/Flagsmith/flagsmith-common/commit/e906002782a2460de7b9a389b8c1c07d87aa9204))


### Features

* **schemas:** Support partially gzip-compressed environment documents ([#157](https://github.com/Flagsmith/flagsmith-common/issues/157)) ([6cb67b6](https://github.com/Flagsmith/flagsmith-common/commit/6cb67b6b3f59263f3dcaa3ceb3a8799530170bf7))


### Bug Fixes

* **Monitoring:** Serve /metrics on a dedicated port ([#158](https://github.com/Flagsmith/flagsmith-common/issues/158)) ([4da371e](https://github.com/Flagsmith/flagsmith-common/commit/4da371e7e68bbf40f9a60b67b0bf6d6595d1d9e6))

## [3.2.1](https://github.com/Flagsmith/flagsmith-common/compare/v3.2.0...v3.2.1) (2026-01-16)


### Bug Fixes

* **Recurring Task:** Prevent incorrect first run near midnight ([#159](https://github.com/Flagsmith/flagsmith-common/issues/159)) ([e07d3f3](https://github.com/Flagsmith/flagsmith-common/commit/e07d3f30d4f8e0fc8a9f3fb3a57c02f97f6ffaa5))
* Relax flagsmith-flag-engine dependency for flagsmith-schemas ([#161](https://github.com/Flagsmith/flagsmith-common/issues/161)) ([0dc71a1](https://github.com/Flagsmith/flagsmith-common/commit/0dc71a11ccc4f29d98ec94bef93f53faf3c4e18b))

## [3.2.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.1.0...v3.2.0) (2026-01-14)


### Features

* Migrate to drf-spectacular ([#153](https://github.com/Flagsmith/flagsmith-common/issues/153)) ([94154b0](https://github.com/Flagsmith/flagsmith-common/commit/94154b01b68da8b0fd121ff32405604623c5011f))
* **schemas:** Add SDK API request and response schemas ([#155](https://github.com/Flagsmith/flagsmith-common/issues/155)) ([65870a7](https://github.com/Flagsmith/flagsmith-common/commit/65870a7ead4770ef573974a98ec257e28dc4815a))

## [3.1.0](https://github.com/Flagsmith/flagsmith-common/compare/v3.0.0...v3.1.0) (2026-01-05)


### Features

* Add DynamoDB document schemas ([#150](https://github.com/Flagsmith/flagsmith-common/issues/150)) ([9f9518b](https://github.com/Flagsmith/flagsmith-common/commit/9f9518b278fd37b45683b1cec498438c81ecc915))
* Annotate DynamoDB schemas with validation code ([#148](https://github.com/Flagsmith/flagsmith-common/issues/148)) ([ff17838](https://github.com/Flagsmith/flagsmith-common/commit/ff178388446190c66366585ecb0c1f18377c4d04))

## [3.0.0](https://github.com/Flagsmith/flagsmith-common/compare/v2.2.7...v3.0.0) (2026-01-05)


### ⚠ BREAKING CHANGES

* Move to uv, add Renovate configuration ([#131](https://github.com/Flagsmith/flagsmith-common/issues/131))

### CI

* Move to uv, add Renovate configuration ([#131](https://github.com/Flagsmith/flagsmith-common/issues/131)) ([4ba7c46](https://github.com/Flagsmith/flagsmith-common/commit/4ba7c46a76bfe471282f36d968ef724aad7d4e9b))
* pre-commit autoupdate ([#125](https://github.com/Flagsmith/flagsmith-common/issues/125)) ([8586918](https://github.com/Flagsmith/flagsmith-common/commit/85869180be3809570d4924afcc06831c7ecc0585))
* pre-commit autoupdate ([#127](https://github.com/Flagsmith/flagsmith-common/issues/127)) ([47bf486](https://github.com/Flagsmith/flagsmith-common/commit/47bf4868e9f55827b3af3c36b699e61cb5000ae1))


### Dependency Updates

* **ci:** update actions/checkout action to v6 ([#133](https://github.com/Flagsmith/flagsmith-common/issues/133)) ([9935082](https://github.com/Flagsmith/flagsmith-common/commit/99350825d6a491cc3f51058dbb35ef1c7a91e8de))
* **ci:** update amannn/action-semantic-pull-request action to v6 ([#135](https://github.com/Flagsmith/flagsmith-common/issues/135)) ([c831ba0](https://github.com/Flagsmith/flagsmith-common/commit/c831ba0c0a7774790d258ce80676f70c5c9214e6))
* **ci:** update postgres docker tag to v15.15 ([#132](https://github.com/Flagsmith/flagsmith-common/issues/132)) ([464c4ac](https://github.com/Flagsmith/flagsmith-common/commit/464c4ac4a297c9f26bb3dacbf31498a402bab035))
* update django to 5.2.9 ([#149](https://github.com/Flagsmith/flagsmith-common/issues/149)) ([e095f69](https://github.com/Flagsmith/flagsmith-common/commit/e095f69e2fcba48e7d2e42b14a92579d09cbdf50))

## [2.2.7](https://github.com/Flagsmith/flagsmith-common/compare/v2.2.6...v2.2.7) (2025-11-12)


### Bug Fixes

* Remove `PROMETHEUS_MULTIPROC_DIR` cleanup logic ([#123](https://github.com/Flagsmith/flagsmith-common/issues/123)) ([0319fd0](https://github.com/Flagsmith/flagsmith-common/commit/0319fd042b85655c730451c187caeea146b3d938))

## [2.2.6](https://github.com/Flagsmith/flagsmith-common/compare/v2.2.5...v2.2.6) (2025-11-11)


### CI

* pre-commit autoupdate ([#119](https://github.com/Flagsmith/flagsmith-common/issues/119)) ([5087b29](https://github.com/Flagsmith/flagsmith-common/commit/5087b29aa98f8753ccee0921c882a08e0f708a7f))


### Bug Fixes

* prometheus multproc dir permissions error ([#120](https://github.com/Flagsmith/flagsmith-common/issues/120)) ([51d9c9a](https://github.com/Flagsmith/flagsmith-common/commit/51d9c9af8a4f99d52821ddd0e0aa45dd309dba53))

## [2.2.5](https://github.com/Flagsmith/flagsmith-common/compare/v2.2.4...v2.2.5) (2025-11-07)


### CI

* pre-commit autoupdate ([#115](https://github.com/Flagsmith/flagsmith-common/issues/115)) ([f5ba6db](https://github.com/Flagsmith/flagsmith-common/commit/f5ba6db2053b9c3a90f3960fc7ea523aefdb3da7))


### Bug Fixes

* Unstable `PROMETHEUS_MULTIPROC_DIR` ([#116](https://github.com/Flagsmith/flagsmith-common/issues/116)) ([b319fd4](https://github.com/Flagsmith/flagsmith-common/commit/b319fd4cf72cb6af134a447ad47df1736d9d00e8))

## [2.2.4](https://github.com/Flagsmith/flagsmith-common/compare/v2.2.3...v2.2.4) (2025-11-03)


### Bug Fixes

* `common.core.utils.TemporaryDirectory` dependent on Django settings ([#113](https://github.com/Flagsmith/flagsmith-common/issues/113)) ([7a4b1cb](https://github.com/Flagsmith/flagsmith-common/commit/7a4b1cb2830a2407341a721d75058dfa72eb19f4))

## [2.2.3](https://github.com/Flagsmith/flagsmith-common/compare/v2.2.2...v2.2.3) (2025-11-03)


### CI

* pre-commit autoupdate ([#108](https://github.com/Flagsmith/flagsmith-common/issues/108)) ([a2ce926](https://github.com/Flagsmith/flagsmith-common/commit/a2ce926df24968cab57e81e39e77838575f7f17f))


### Bug Fixes

* reduce sleep time in timeout tests and add elapsed time checks ([#111](https://github.com/Flagsmith/flagsmith-common/issues/111)) ([630e02f](https://github.com/Flagsmith/flagsmith-common/commit/630e02f0483fa629648beb9402cacde8a5188fa2))
* Temporary directories are not removed ([#109](https://github.com/Flagsmith/flagsmith-common/issues/109)) ([5e2f66f](https://github.com/Flagsmith/flagsmith-common/commit/5e2f66ff9c4ea4f8dda19a98444d3644396dbcf5))

## [2.2.2](https://github.com/Flagsmith/flagsmith-common/compare/v2.2.1...v2.2.2) (2025-10-24)


### Bug Fixes

* **tests/timeout:** increase sleep duration ([#106](https://github.com/Flagsmith/flagsmith-common/issues/106)) ([92271df](https://github.com/Flagsmith/flagsmith-common/commit/92271df94e5cd5e86534a8f0dd61f4252e42c590))
* worker thread getting stuck ([#105](https://github.com/Flagsmith/flagsmith-common/issues/105)) ([c0b8dde](https://github.com/Flagsmith/flagsmith-common/commit/c0b8ddeb1419de5d35d717784750070d78a218fa))

## [2.2.1](https://github.com/Flagsmith/flagsmith-common/compare/v2.2.0...v2.2.1) (2025-10-23)


### CI

* pre-commit autoupdate ([#101](https://github.com/Flagsmith/flagsmith-common/issues/101)) ([2703109](https://github.com/Flagsmith/flagsmith-common/commit/2703109ef70bd02f732ca368c0b8eabda37ce546))
* pre-commit autoupdate ([#103](https://github.com/Flagsmith/flagsmith-common/issues/103)) ([232f385](https://github.com/Flagsmith/flagsmith-common/commit/232f385eeb87d0befca012851b6f1e57a079ea0a))

## [2.2.0](https://github.com/Flagsmith/flagsmith-common/compare/v2.1.0...v2.2.0) (2025-09-04)


### CI

* pre-commit autoupdate ([#97](https://github.com/Flagsmith/flagsmith-common/issues/97)) ([a21d125](https://github.com/Flagsmith/flagsmith-common/commit/a21d125e2afade0b3b99cabe6e88a2f258acce10))


### Features

* **utils:** New is_database_replica_setup utility ([#100](https://github.com/Flagsmith/flagsmith-common/issues/100)) ([1c6c522](https://github.com/Flagsmith/flagsmith-common/commit/1c6c5222798ec5866b0d55b9bde1379b2cda8b3f))

## [2.1.0](https://github.com/Flagsmith/flagsmith-common/compare/v2.0.0...v2.1.0) (2025-09-02)


### CI

* pre-commit autoupdate ([#92](https://github.com/Flagsmith/flagsmith-common/issues/92)) ([aeb7520](https://github.com/Flagsmith/flagsmith-common/commit/aeb752000b8c7dbae9b2337bb0e7ee18aa3af6df))


### Features

* **utils:** Allow for explicit use of database replicas ([#95](https://github.com/Flagsmith/flagsmith-common/issues/95)) ([617861b](https://github.com/Flagsmith/flagsmith-common/commit/617861b5cdd1ef9c329463182bddc2d2746a1060))

## [2.0.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.15.1...v2.0.0) (2025-08-07)


### ⚠ BREAKING CHANGES

* Move segment and metadata serializers back to core ([#93](https://github.com/Flagsmith/flagsmith-common/issues/93))

### Refactoring

* Move segment and metadata serializers back to core ([#93](https://github.com/Flagsmith/flagsmith-common/issues/93)) ([a6b997b](https://github.com/Flagsmith/flagsmith-common/commit/a6b997b85b2b5987520bd5ceb8a082f169eb1955))

## [1.15.1](https://github.com/Flagsmith/flagsmith-common/compare/v1.15.0...v1.15.1) (2025-07-29)


### CI

* pre-commit autoupdate ([#87](https://github.com/Flagsmith/flagsmith-common/issues/87)) ([d696487](https://github.com/Flagsmith/flagsmith-common/commit/d696487c57803f19651095d5ad60da6c5848e808))

## [1.15.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.14.0...v1.15.0) (2025-06-12)


### CI

* pre-commit autoupdate ([#82](https://github.com/Flagsmith/flagsmith-common/issues/82)) ([abec78b](https://github.com/Flagsmith/flagsmith-common/commit/abec78bac928faab977faeb82e3bf3761435a062))
* pre-commit autoupdate ([#86](https://github.com/Flagsmith/flagsmith-common/issues/86)) ([b4d45d9](https://github.com/Flagsmith/flagsmith-common/commit/b4d45d98e57a2f62cb497cde7f128443738ea406))


### Features

* **test-tools:** Add `run_tasks` fixture ([#85](https://github.com/Flagsmith/flagsmith-common/issues/85)) ([9bd0855](https://github.com/Flagsmith/flagsmith-common/commit/9bd0855b88bc7680a24243664d8e10352644e892))

## [1.14.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.13.0...v1.14.0) (2025-05-30)


### CI

* pre-commit autoupdate ([#76](https://github.com/Flagsmith/flagsmith-common/issues/76)) ([2ac3408](https://github.com/Flagsmith/flagsmith-common/commit/2ac3408eb772fddd6dc06a6750829085121733e4))


### Docs

* **test-tools:** Clarify installation instructions ([#80](https://github.com/Flagsmith/flagsmith-common/issues/80)) ([b6a250b](https://github.com/Flagsmith/flagsmith-common/commit/b6a250bd49aba0fc7750a389bcf59f2bdeebce27))


### Features

* Support task backoff ([#81](https://github.com/Flagsmith/flagsmith-common/issues/81)) ([a736a68](https://github.com/Flagsmith/flagsmith-common/commit/a736a68cfb8d4cfa9e87601aabe937fbae651b01))

## [1.13.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.12.1...v1.13.0) (2025-05-19)


### CI

* Add test coverage ([#73](https://github.com/Flagsmith/flagsmith-common/issues/73)) ([1cac2c9](https://github.com/Flagsmith/flagsmith-common/commit/1cac2c951b3bb57f44251d729d8090114d217758))
* pre-commit autoupdate ([#69](https://github.com/Flagsmith/flagsmith-common/issues/69)) ([df9f9ee](https://github.com/Flagsmith/flagsmith-common/commit/df9f9ee90e949f99ddc28ada10d7d20e278dd9a3))


### Features

* Separate task processor database ([#68](https://github.com/Flagsmith/flagsmith-common/issues/68)) ([fd2373e](https://github.com/Flagsmith/flagsmith-common/commit/fd2373e2043d1131ac5854fb018547784211126a))

## [1.12.1](https://github.com/Flagsmith/flagsmith-common/compare/v1.12.0...v1.12.1) (2025-05-06)


### Bug Fixes

* metadata-incorrectly-linked-to-entity ([#57](https://github.com/Flagsmith/flagsmith-common/issues/57)) ([707496d](https://github.com/Flagsmith/flagsmith-common/commit/707496da2e3599a8067c2637d8c10566a64d800d))

## [1.12.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.11.0...v1.12.0) (2025-04-30)


### CI

* pre-commit autoupdate ([#66](https://github.com/Flagsmith/flagsmith-common/issues/66)) ([9c38998](https://github.com/Flagsmith/flagsmith-common/commit/9c38998f405ce59bf67b3db7790ec83a0a9abdd9))


### Features

* Generate metrics documentation ([#65](https://github.com/Flagsmith/flagsmith-common/issues/65)) ([c9c4935](https://github.com/Flagsmith/flagsmith-common/commit/c9c4935afd12f24665779c0a0a7b98f3e9da7dc3))
* **test-tools:** Add `snapshot` fixture for snapshot testing ([c9c4935](https://github.com/Flagsmith/flagsmith-common/commit/c9c4935afd12f24665779c0a0a7b98f3e9da7dc3))


### Bug Fixes

* **tests:** `clear_lru_caches` fixture conflicts with `saas_mode`/`enterprise_mode` pytest markers ([c9c4935](https://github.com/Flagsmith/flagsmith-common/commit/c9c4935afd12f24665779c0a0a7b98f3e9da7dc3))

## [1.11.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.10.0...v1.11.0) (2025-04-25)


### CI

* pre-commit autoupdate ([#54](https://github.com/Flagsmith/flagsmith-common/issues/54)) ([49268aa](https://github.com/Flagsmith/flagsmith-common/commit/49268aaf600cba1411ca6000f8936e3afb11d743))


### Features

* Add `flagsmith healthcheck` command ([#60](https://github.com/Flagsmith/flagsmith-common/issues/60)) ([1eb58f3](https://github.com/Flagsmith/flagsmith-common/commit/1eb58f3bd07b19fb6875fbd82a547eca1f24ea1a))
* Deliver the deployed API version to an HTTP response header ([#59](https://github.com/Flagsmith/flagsmith-common/issues/59)) ([64037d3](https://github.com/Flagsmith/flagsmith-common/commit/64037d31ae59af26449e17f6fb36a0f3bcb3e26a))


### Bug Fixes

* **tests:** Inaccurate`freeze_time` for a certain timestamp ([#63](https://github.com/Flagsmith/flagsmith-common/issues/63)) ([74c73b4](https://github.com/Flagsmith/flagsmith-common/commit/74c73b49b908897308dedf2f05400ba7dd65111b))

## [1.10.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.9.0...v1.10.0) (2025-04-22)


### Features

* Ability to log WSGI `environ` in JSON logs, `log_extra` utility ([#55](https://github.com/Flagsmith/flagsmith-common/issues/55)) ([bf48843](https://github.com/Flagsmith/flagsmith-common/commit/bf48843c86214f4b57eeed956ca700e520ab7bba))

## [1.9.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.8.0...v1.9.0) (2025-04-16)


### CI

* pre-commit autoupdate ([#46](https://github.com/Flagsmith/flagsmith-common/issues/46)) ([1d35c43](https://github.com/Flagsmith/flagsmith-common/commit/1d35c43870028885373b5ffcbcd07c41c8a94b29))
* pre-commit autoupdate ([#52](https://github.com/Flagsmith/flagsmith-common/issues/52)) ([e852305](https://github.com/Flagsmith/flagsmith-common/commit/e8523054870215def2489eb7e415116991f00387))


### Features

* Add `flagsmith_http_server_response_size_bytes` metric ([#49](https://github.com/Flagsmith/flagsmith-common/issues/49)) ([8e2b042](https://github.com/Flagsmith/flagsmith-common/commit/8e2b042450f8006d894669a5b5d712df35ca1e8d))
* **task-processor:** Add `task_type` label to task processor metrics ([#51](https://github.com/Flagsmith/flagsmith-common/issues/51)) ([42f7365](https://github.com/Flagsmith/flagsmith-common/commit/42f73657694289865dcf5e2ff25082cbd3ac571d))
* **test-tools:** SaaS/Enterprise mode markers, update documentation ([#53](https://github.com/Flagsmith/flagsmith-common/issues/53)) ([9f23a7d](https://github.com/Flagsmith/flagsmith-common/commit/9f23a7d5d6e93a490d80f6390d9952232436be96))

## [1.8.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.7.1...v1.8.0) (2025-04-07)


### Features

* **utils/is_oss:** Add a function to check oss deployment mode ([#44](https://github.com/Flagsmith/flagsmith-common/issues/44)) ([13c2016](https://github.com/Flagsmith/flagsmith-common/commit/13c2016f5b384818e9e796dea226d045d8769094))


### Bug Fixes

* Trailing slash in default routes, add tests for default routes ([#43](https://github.com/Flagsmith/flagsmith-common/issues/43)) ([29b3256](https://github.com/Flagsmith/flagsmith-common/commit/29b32565b676b9210bcb2608b9e51bfaa28d5883))

## [1.7.1](https://github.com/Flagsmith/flagsmith-common/compare/v1.7.0...v1.7.1) (2025-04-04)


### Bug Fixes

* Regex url paths used as simple url path values ([#41](https://github.com/Flagsmith/flagsmith-common/issues/41)) ([ef1842e](https://github.com/Flagsmith/flagsmith-common/commit/ef1842e6a70d8388d6588e4f1fe290e186719f04))

## [1.7.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.6.0...v1.7.0) (2025-04-04)


### Features

* Add common namespace for metrics ([#40](https://github.com/Flagsmith/flagsmith-common/issues/40)) ([7588379](https://github.com/Flagsmith/flagsmith-common/commit/7588379b19e13ff2173bb34221389cb809ac6513))
* Add Task Processor metrics ([#27](https://github.com/Flagsmith/flagsmith-common/issues/27)) ([d0ea561](https://github.com/Flagsmith/flagsmith-common/commit/d0ea5619b6e711bccd023655dd2858dfdf33aeef))


### Bug Fixes

* `PROMETHEUS_MULTIPROC_DIR` deleted prematurely ([#38](https://github.com/Flagsmith/flagsmith-common/issues/38)) ([ca396df](https://github.com/Flagsmith/flagsmith-common/commit/ca396df49a2b872f0dceca1bde08696f9d45fe43))
* Unnecessary regex path definitions for `/metrics`, `/version`, healthcheck routes ([#36](https://github.com/Flagsmith/flagsmith-common/issues/36)) ([5550108](https://github.com/Flagsmith/flagsmith-common/commit/55501086ca061ee25c3c4e945d86abf6afd94dc0))

## [1.6.0](https://github.com/Flagsmith/flagsmith-common/compare/v1.5.2...v1.6.0) (2025-04-03)


### CI

* Add release-please, publish to PyPI ([#20](https://github.com/Flagsmith/flagsmith-common/issues/20)) ([6fdfe69](https://github.com/Flagsmith/flagsmith-common/commit/6fdfe698e52b814e9c38531af66b3b21656f3152))
* Hide `chore` commits from release-please ([#25](https://github.com/Flagsmith/flagsmith-common/issues/25)) ([328d1b3](https://github.com/Flagsmith/flagsmith-common/commit/328d1b397c79b8a74ca7d83849f8a63655ff14e9))
* pre-commit autoupdate ([#34](https://github.com/Flagsmith/flagsmith-common/issues/34)) ([07920e4](https://github.com/Flagsmith/flagsmith-common/commit/07920e49411ef637c388045fb5f62f86df8c9ba5))


### Docs

* Correct metric tags in README.md ([#21](https://github.com/Flagsmith/flagsmith-common/issues/21)) ([e5050d5](https://github.com/Flagsmith/flagsmith-common/commit/e5050d55950e12cd833635893790a0c8ff1fb457))


### Features

* Add Task processor ([#26](https://github.com/Flagsmith/flagsmith-common/issues/26)) ([9e224f1](https://github.com/Flagsmith/flagsmith-common/commit/9e224f121ffbb32d332f648d31b9089cacfce6c7))
* Provide documented routes as labels ([#33](https://github.com/Flagsmith/flagsmith-common/issues/33)) ([3adfffa](https://github.com/Flagsmith/flagsmith-common/commit/3adfffae866966f2a58c600e66911a3f4446e3ad))


### Bug Fixes

* `psycopg2` dependency causes building from source ([#30](https://github.com/Flagsmith/flagsmith-common/issues/30)) ([63a80ac](https://github.com/Flagsmith/flagsmith-common/commit/63a80ac8470104452e40b8b5b0eaf8849c0e2471))
* **ci:** `poetry-lock` pre-commit hook is failing in CI ([#23](https://github.com/Flagsmith/flagsmith-common/issues/23)) ([fe86fb4](https://github.com/Flagsmith/flagsmith-common/commit/fe86fb440e4afb52566db1639208171472ca3408))
* **ci:** Missing release-please manifest ([#22](https://github.com/Flagsmith/flagsmith-common/issues/22)) ([85aca5a](https://github.com/Flagsmith/flagsmith-common/commit/85aca5ad56b641886cf7aa8663ac82e2c63ac569))
* **docs:** `http_server` metrics not correctly documented in README ([#32](https://github.com/Flagsmith/flagsmith-common/issues/32)) ([16169f8](https://github.com/Flagsmith/flagsmith-common/commit/16169f83a730ff0ece8dc8663b1cccec9de8a0b1))
* **get_recurringtasks_to_process:** Add last_picked_at ([#37](https://github.com/Flagsmith/flagsmith-common/issues/37)) ([7ac2e3b](https://github.com/Flagsmith/flagsmith-common/commit/7ac2e3b36440e5f63da8bb8420dd115717ef278a))
* **test-tools:** Registry state is not properly cleared between tests ([5ad6414](https://github.com/Flagsmith/flagsmith-common/commit/5ad64147b5ccb65df0a7db7d030c5b00e1ccb47f))

## [v1.5.2](https://github.com/Flagsmith/flagsmith-common/releases/tag/v1.5.2) - 25 Mar 2025

### What's Changed

- fix: Liveness probe performs database queries by [@khvn26](https://github.com/khvn26) in https://github.com/Flagsmith/flagsmith-common/pull/19

**Full Changelog**: https://github.com/Flagsmith/flagsmith-common/compare/v1.5.1...v1.5.2

[Changes][v1.5.2]

<a name="v1.5.1"></a>

## [v1.5.1](https://github.com/Flagsmith/flagsmith-common/releases/tag/v1.5.1) - 25 Mar 2025

### What's Changed

- fix: Rule is asserted in `SegmentSerializer` when `segment` is not `None` by [@khvn26](https://github.com/khvn26) in https://github.com/Flagsmith/flagsmith-common/pull/18

**Full Changelog**: https://github.com/Flagsmith/flagsmith-common/compare/v1.5.0...v1.5.1

[Changes][v1.5.1]

<a name="v1.5.0"></a>

## [v1.5.0](https://github.com/Flagsmith/flagsmith-common/releases/tag/v1.5.0) - 25 Mar 2025

### What's Changed

- feat: Add `version_of` to rules and conditions serializers by [@zachaysan](https://github.com/zachaysan) in https://github.com/Flagsmith/flagsmith-common/pull/11
- feat: Add healthcheck views + urls, typing, ruff linting, src layout by [@khvn26](https://github.com/khvn26) in https://github.com/Flagsmith/flagsmith-common/pull/13
- feat: Prometheus support, core entrypoint, packaging improvements by [@khvn26](https://github.com/khvn26) and [@rolodato](https://github.com/rolodato) in https://github.com/Flagsmith/flagsmith-common/pull/17
- feat: Add `MANAGE_SEGMENT_OVERRIDES` permission by [@francescolofranco](https://github.com/francescolofranco) in https://github.com/Flagsmith/flagsmith-common/pull/14
- feat: Add Makefile for development setup and installation instructions by [@francescolofranco](https://github.com/francescolofranco) in https://github.com/Flagsmith/flagsmith-common/pull/15
- fix: Clarify change request wording by [@zachaysan](https://github.com/zachaysan) in https://github.com/Flagsmith/flagsmith-common/pull/10
- fix: Handle missing condition by [@zachaysan](https://github.com/zachaysan) in https://github.com/Flagsmith/flagsmith-common/pull/12
- fix: `self_hosted_data` is cached indefinitely by [@khvn26](https://github.com/khvn26) in https://github.com/Flagsmith/flagsmith-common/pull/16

### New Contributors

- [@francescolofranco](https://github.com/francescolofranco) made their first contribution in https://github.com/Flagsmith/flagsmith-common/pull/15
- [@rolodato](https://github.com/rolodato) made their first contribution in https://github.com/Flagsmith/flagsmith-common/pull/17

**Full Changelog**: https://github.com/Flagsmith/flagsmith-common/compare/v1.4.2...v1.5.0

[Changes][v1.5.0]

<a name="v1.4.2"></a>

## [v1.4.2](https://github.com/Flagsmith/flagsmith-common/releases/tag/v1.4.2) - 04 Dec 2024

### What's Changed

- fix: segment limit validation versioning by [@matthewelwell](https://github.com/matthewelwell) in https://github.com/Flagsmith/flagsmith-common/pull/9

**Full Changelog**: https://github.com/Flagsmith/flagsmith-common/compare/v1.4.1...v1.4.2

[Changes][v1.4.2]

<a name="v1.4.1"></a>

## [v1.4.1](https://github.com/Flagsmith/flagsmith-common/releases/tag/v1.4.1) - 04 Dec 2024

### What's Changed

- fix: segment limit validation versioning by [@matthewelwell](https://github.com/matthewelwell) in https://github.com/Flagsmith/flagsmith-common/pull/8

**Full Changelog**: https://github.com/Flagsmith/flagsmith-common/compare/v1.4.0...v1.4.1

[Changes][v1.4.1]

<a name="v1.4.0"></a>

## [v1.4.0](https://github.com/Flagsmith/flagsmith-common/releases/tag/v1.4.0) - 04 Dec 2024

### What's Changed

- feat(org/permissions): Add org permission constants by [@gagantrivedi](https://github.com/gagantrivedi) in https://github.com/Flagsmith/flagsmith-common/pull/7

**Full Changelog**: https://github.com/Flagsmith/flagsmith-common/compare/v1.3.0...v1.4.0

[Changes][v1.4.0]

<a name="v1.3.0"></a>

## [v1.3.0](https://github.com/Flagsmith/flagsmith-common/releases/tag/v1.3.0) - 03 Dec 2024

### What's Changed

- fix: Ensure owning segment matches to parent segment from rule or condition by [@zachaysan](https://github.com/zachaysan) in https://github.com/Flagsmith/flagsmith-common/pull/5

**Full Changelog**: https://github.com/Flagsmith/flagsmith-common/compare/v1.2.0...v1.3.0

[Changes][v1.3.0]

<a name="v1.2.0"></a>

## [v1.2.0](https://github.com/Flagsmith/flagsmith-common/releases/tag/v1.2.0) - 05 Nov 2024

### What's Changed

- feat(env/perms): add cr related perms to tag_supported_permissions by [@gagantrivedi](https://github.com/gagantrivedi) in https://github.com/Flagsmith/flagsmith-common/pull/6

### New Contributors

- [@gagantrivedi](https://github.com/gagantrivedi) made their first contribution in https://github.com/Flagsmith/flagsmith-common/pull/6

**Full Changelog**: https://github.com/Flagsmith/flagsmith-common/compare/v1.1.0...v1.2.0

[Changes][v1.2.0]

<a name="v1.1.0"></a>

## [v1.1.0](https://github.com/Flagsmith/flagsmith-common/releases/tag/v1.1.0) - 23 Oct 2024

### What's Changed

- chore: add configuration files by [@matthewelwell](https://github.com/matthewelwell) in https://github.com/Flagsmith/flagsmith-common/pull/2
- deps: lock to django 4 by [@matthewelwell](https://github.com/matthewelwell) in https://github.com/Flagsmith/flagsmith-common/pull/3
- feat: Add workflows change request concerns by [@zachaysan](https://github.com/zachaysan) in https://github.com/Flagsmith/flagsmith-common/pull/4

### New Contributors

- [@zachaysan](https://github.com/zachaysan) made their first contribution in https://github.com/Flagsmith/flagsmith-common/pull/4

**Full Changelog**: https://github.com/Flagsmith/flagsmith-common/compare/v1.0.0...v1.1.0

[Changes][v1.1.0]

<a name="v1.0.0"></a>

## [v1.0.0](https://github.com/Flagsmith/flagsmith-common/releases/tag/v1.0.0) - 18 Jul 2024

### What's Changed

- feat: add serializers for versioning change requests by [@matthewelwell](https://github.com/matthewelwell) in https://github.com/Flagsmith/flagsmith-common/pull/1

### New Contributors

- [@matthewelwell](https://github.com/matthewelwell) made their first contribution in https://github.com/Flagsmith/flagsmith-common/pull/1

**Full Changelog**: https://github.com/Flagsmith/flagsmith-common/commits/v1.0.0

[Changes][v1.0.0]

[v1.5.2]: https://github.com/Flagsmith/flagsmith-common/compare/v1.5.1...v1.5.2
[v1.5.1]: https://github.com/Flagsmith/flagsmith-common/compare/v1.5.0...v1.5.1
[v1.5.0]: https://github.com/Flagsmith/flagsmith-common/compare/v1.4.2...v1.5.0
[v1.4.2]: https://github.com/Flagsmith/flagsmith-common/compare/v1.4.1...v1.4.2
[v1.4.1]: https://github.com/Flagsmith/flagsmith-common/compare/v1.4.0...v1.4.1
[v1.4.0]: https://github.com/Flagsmith/flagsmith-common/compare/v1.3.0...v1.4.0
[v1.3.0]: https://github.com/Flagsmith/flagsmith-common/compare/v1.2.0...v1.3.0
[v1.2.0]: https://github.com/Flagsmith/flagsmith-common/compare/v1.1.0...v1.2.0
[v1.1.0]: https://github.com/Flagsmith/flagsmith-common/compare/v1.0.0...v1.1.0
[v1.0.0]: https://github.com/Flagsmith/flagsmith-common/tree/v1.0.0

<!-- Generated by https://github.com/rhysd/changelog-from-release v3.7.2 -->
