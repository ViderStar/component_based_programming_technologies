![Вокладка: аб’ект Student ператвараецца ў 76 байт JSON і адпраўляецца як 4 байты даўжыні, 8 байт назвы фармату і даныя](.github/assets/cover.be.svg)

[English](README.md) · [Русский](README.ru.md) · **Беларуская**

<p align="center">
  <a href="reports/">Справаздачы</a> ·
  <a href="labs_info/">Тэорыя лабараторных</a> ·
  <a href="docs/">Матэрыялы курса</a> ·
  <a href="1OKT_2026/">Метадычкі 2026</a> ·
  <a href="lab1/extras/">Дапаўненні да лаб. 1</a>
</p>

Лабараторныя работы па курсе **«Тэхналогіі кампанентнага праграмавання»**, магістратура БДУІР (факультэт камп’ютарных сістэм і сетак, ПОІТ, ПІ), 2026. Python 3.12, вокны на wxPython і запуск з каманднага радка; частка работ выкарыстоўвае Java (Jython, JSP на Tomcat) і C# (.NET). Курс ідзе ад аб’екта і яго байтаў да выкліку выдаленага модуля: серыялізаваць аб’ект і перадаць па сетцы, апублікаваць COM-сервер, звязаць Python з Java і C#, запускаць праграмы з кампанентаў, паскараць код праз Cython, апісваць кантракты праз `zope.interface` і даследаваць клас падчас выканання.

Кіраўнік: **Алег Герман**, кандыдат навук, дацэнт, каф. ІТАС. Студэнт: **Арцём Лебядзевіч**.

## Лабараторныя

| № | Работа | Што ўнутры | Дакументы |
| --- | --- | --- | --- |
| 1 | Серыялізацыя і дэсерыялізацыя | pickle і JSON, файлы, TCP з прэфіксам даўжыні, здымак GUI-формы, WebP як байты і base64 | [код](lab1/) · [тэорыя](labs_info/lab1_theory.md) · [справаздача](reports/lab1/lab1_report.pdf) |
| 2 | COM-сервер | COM-клас калькулятара, рэгістрацыя, актывацыя па-за працэсам, кліенты: wx-клавіятура, Excel, HTML | [код](lab2/) · [тэорыя](labs_info/lab2_theory.md) · [справаздача](reports/lab2/lab2_report.pdf) |
| 3 | Brython | Python на вэб-старонцы: карані мнагачлена, прагноз лінейнай рэгрэсіі, оптымум функцыі | [код](lab3/) · [тэорыя](labs_info/lab3_theory.md) · [справаздача](reports/lab3/lab3_report.pdf) |
| 4 | Jython | Java-класы з Python, Swing-праграма з меню: дзве карцінкі і сінусоіда | [код](lab4/) · [тэорыя](labs_info/lab4_theory.md) · [справаздача](reports/lab4/lab4_report.pdf) |
| 5 | JSP | JSP-старонкі і JavaBeans на Tomcat: курсы валют, PNG, нарысаваны старонкай, перакладчык, сайт | [код](lab5/) · [тэорыя](labs_info/lab5_theory.md) · [справаздача](reports/lab5/lab5_report.pdf) |
| 6 | Струменевы галасавы сервер | струмені відарысаў і WAV на `http.server`, запіс, распазнаванне маўлення, класіфікатар MFCC + SVM | [код](lab6/) · [тэорыя](labs_info/lab6_theory.md) · [справаздача](reports/lab6/lab6_report.pdf) |
| 7 | Python ⇄ C# | PyTorch → ONNX → ONNX Runtime у .NET, крос-энтрапія, Python.NET у абодва бакі, працэс з JSON | [код](lab7/) · [тэорыя](labs_info/lab7_theory.md) · [справаздача](reports/lab7/lab7_report.pdf) |
| 8 | Кампаненты, што запускаюць праграмы | адзін модуль на кампанент, пошук праз `importlib`: Excel, браўзер, медыяплэер, Блокнот, памер файла, пусты файл, бягучы каталог, загаловак акна | [код](lab8/) · [тэорыя](labs_info/lab8_theory.md) · [справаздача](reports/lab8/lab8_report.pdf) |
| 9 | Cython | `.pyx` + `cythonize`, тыпы C, `cdef`/`cpdef`, тыпізаваныя memoryview, cProfile і `cython -a` | [код](lab9/) · [тэорыя](labs_info/lab9_theory.md) · [справаздача](reports/lab9/lab9_report.pdf) |
| 10 | Інтэрфейсы і адаптары | `zope.interface`: кантракты, `@implementer`, `verifyObject`, адаптары для састарэлых класаў, рэестр `Components` | [код](lab10/) · [тэорыя](labs_info/lab10_theory.md) · [справаздача](reports/lab10/lab10_report.pdf) |

Дапаўненні да лаб. 1 у [`lab1/extras/`](lab1/extras/) (апісаны ў справаздачы па лаб. 1):

| Дапаўненне | Што ўнутры | Дакументы |
| --- | --- | --- |
| `rpc` | XML-RPC сервер, кліенты на Python і Java, XML-RPC супраць REST і CGI | [тэорыя](labs_info/lab1_extra_rpc_theory.md) · [справаздача](reports/lab1_extra_rpc_report.md) |
| `wxui` | wxPython: панэль інструментаў, WebView, каляндар, Office, PDF | [тэорыя](labs_info/lab1_extra_wxui_theory.md) · [справаздача](reports/lab1_extra_wxui_report.md) |
| `reflection` | дынамічны `Student`, `inspect`, метады падчас выканання, мост Java → Python | [тэорыя](labs_info/lab1_extra_reflection_theory.md) · [справаздача](reports/lab1_extra_reflection_report.md) |

Кожная справаздача ёсць і ў Markdown у [`reports/`](reports/) (`labN_report.md`), і як зыходнік LaTeX побач з PDF.

## Хуткі старт

Патрэбны Python 3.12 (колаў wxPython для 3.14 пакуль няма).

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
python scripts/make_assets.py
python scripts/fetch_runtimes.py   # Brython (лаб. 3), jar Jython (лаб. 4), Tomcat 9 (лаб. 5, патрэбны JDK), .NET SDK (лаб. 7)
python main.py                     # GUI-лаўнчар
```

| Каманда | Што робіць |
| --- | --- |
| `python main.py --lab N` | дэма работы `N` (ад 1 да 10) у кансолі |
| `python main.py --lab N --gui` | акно работы `N`; у кожным акне ёсць спіс **Cases**: **Run** або **All** пакрывае заданне |
| `python main.py --extra rpc` / `wxui` / `reflection` | дапаўненне да лаб. 1 (`--gui` — акно) |
| `python main.py --all` | кансольныя дэма ўсіх работ і дапаўненняў |
| `python -m lab3.server` | сайт на Brython: `http://127.0.0.1:8030/` |
| `python -m lab5.server` | Tomcat з JSP-праграмай: `http://127.0.0.1:8040/lab5/` |
| `python -m lab6.server` | галасавы сервер: `http://127.0.0.1:8050/` |
| `python -m lab7.iris` | навучыць IrisNet і запісаць `artifacts/lab7/iris_model.onnx` і `iris_scaler.json` |
| `LAB8_LAUNCH=1 python -m lab8.runner` | кампаненты сапраўды запускаюць Excel, браўзер, медыяплэер і тэкставы рэдактар (без зменнай — прабны прагон) |
| `python lab9/setup.py build_ext --inplace` | сабраць пашырэнні Cython |
| `python -m unittest tests.test_labs -v` | тэсты (`tests/test_lab8.py`, `test_lab9.py`, `test_lab10.py` — познія работы) |

## Нататкі

- **Лаб. 1:** паведамленне ў TCP — гэта 4 байты даўжыні (big-endian), 8 байт назвы фармату і даныя, таму абрэзка `recv(1024)` з метадычкі немагчымая. У JSON фота захоўваецца як base64 разам з `mime` і `filename`.
- **Лаб. 4, 5:** Java шукаецца ў `JAVA_HOME`, `/Library/Java/JavaVirtualMachines` і `PATH`; выкарыстоўваецца Tomcat 9, бо Tomcat 8.5 з метадычкі не кампілюе JSP на JDK 17. Без Java выпадкі лаб. 4 прапускаюцца.
- **Лаб. 6:** першае пытанне будуе навучальную выбарку TTS і навучае класіфікатар (каля дзвюх хвілін); распазнаванне маўлення ідзе праз бясплатны Google Web Speech API.
- **Лаб. 8:** галіна Windows (COM Excel, `FindWindowW`/`WM_SETTEXT`, `wmplayer.exe`) запускалася толькі як тэкст прабнага прагону; на macOS сапраўдныя запускі ідуць праз AppleScript.
- **Лаб. 9:** патрэбны кампілятар C; `bottle.dat` з метадычкі не прыкладзены, `lab9/heat.py` стварае замену.

## Падрабязнасці

Мэты курса:

1. Серыялізаваць уласны аб’ект і выяву, аднавіць іх у іншым працэсе і па TCP.
2. Апублікаваць калькулятар як COM-сервер і выклікаць яго з акна, Excel і вэб-старонкі.
3. Напісаць кліенцкі сайт на Python (Brython): карані мнагачлена, прагноз лінейнай рэгрэсіі, аптымум функцыі.
4. Звязаць Java і Python (Jython): выкарыстоўваць класы Java з Python, намаляваць дзве карцінкі і сінусоіду з меню Swing.
5. Напісаць JSP-старонкі на Tomcat: курсы даляра і еўра, PNG, намаляваны старонкай, перакладчык англійская ⇄ руская, сайт, адпраўлены праз `PrintWriter`.
6. Перадаваць выявы і WAV струменем з `http.server`; запісаць пытанне, распазнаць яго, класіфікаваць на серверы па MFCC і адказаць WAV.
7. Навучыць сетку ў PyTorch, запусціць яе ў C# праз ONNX з тым самым нармалізатарам; выклікаць Python з C# і C# з Python.
8. Напісаць восем кампанентаў, па модулі на кожны, якія запускаюць Excel, браўзер, медыяплэер і Блакнот і працуюць з файламі і загалоўкамі вокнаў.
9. Паскорыць Python з дапамогай Cython: тыпізаванае складанне, лікавае інтэграванне на `cdef`/`cpdef`, ураўненне цеплаправоднасці на memoryview.
10. Апісаць кантракты праз `zope.interface`, адаптаваць састарэлы SMS-клас да `INotifier` і шукаць адаптары ў рэестры.
11. Дапаўненні: выклікаць функцыю ў іншым працэсе, сабраць настольную праграму з віджэтаў wx, даследаваць і змяняць клас падчас выканання.

Як звязаны лабараторныя:

```
Лаб. 1: аб’ект ↔ байты ↔ сетка
  ├──► дапаўненне rpc: байты становяцца выклікам метаду
  │      └──► дапаўненне reflection: імя метаду — радок, вызначаецца падчас выканання
  └──► Лаб. 2: выклік ідзе ў зарэгістраваны кампанент (COM)

дапаўненне wxui: GUI-кампаненты, якія выкарыстоўвае кожнае акно
```

<details>
<summary>Тэорыя па лабараторных: тэма і ключавыя словы</summary>

- **[Лаб. 1](labs_info/lab1_theory.md).** Тэма: pickle / JSON, файлы, TCP, здымак GUI, WebP і base64. Ключавыя словы: паток байтаў, `dump`/`load`, прэфікс даўжыні, data URL.
- **[Лаб. 2](labs_info/lab2_theory.md).** Тэма: COM-клас калькулятара, рэгістрацыя, актывацыя па-за працэсам, кліенты (клавіятура на wx, Excel, HTML). Ключавыя словы: ProgID, CLSID, LocalServer32, `IDispatch`, HRESULT.
- **[Лаб. 3](labs_info/lab3_theory.md).** Тэма: скрыпты Python у HTML-старонцы, падзеі DOM, canvas, адзін і той самы лікавы модуль у браўзеры і ў CPython. Ключавыя словы: `brython()`, `browser.document`, `bind`, `pythonpath`.
- **[Лаб. 4](labs_info/lab4_theory.md).** Тэма: Java ⇄ Python на JVM, падклас Java-класа на Python, меню Swing, `paintComponent`, `PythonInterpreter`. Ключавыя словы: `jython-standalone.jar`, `sys.path.append(jar)`, `JFrame`, `JMenuBar`, `Graphics2D`.
- **[Лаб. 5](labs_info/lab5_theory.md).** Тэма: JSP-старонкі і JavaBeans на Tomcat, war, сабраны `javac` і `jar`, адказы ў HTML і PNG. Ключавыя словы: `<%! %>`, `<%= %>`, `jsp:useBean`, `scope="session"`, `ImageIO.write`, `response.getWriter()`.
- **[Лаб. 6](labs_info/lab6_theory.md).** Тэма: струменевая перадача праз `http.server` (PNG, `multipart/x-mixed-replace`, WAV з `Range`), мікрафон → WAV → калонкі, маўленне ў тэкст, навучальная выбарка TTS, намеры па MFCC + SVM. Ключавыя словы: `wfile.write` часткамі, `206 Partial Content`, `sounddevice`, `recognize_google`, `librosa.feature.mfcc`, `SVC`.
- **[Лаб. 7](labs_info/lab7_theory.md).** Тэма: IrisNet у PyTorch → `iris_model.onnx` → `Microsoft.ML.OnnxRuntime`, нармалізатар і тыпы ўзгоднены ў C#, перакрыжаваная энтрапія, Python.NET (CPython у .NET, CoreCLR у Python), `Process` + JSON. Ключавыя словы: `torch.onnx.export`, `dynamic_shapes`, `InferenceSession`, `DenseTensor<float>`, `Py.GIL()`, `load("coreclr")`, `clr.AddReference`.
- **[Лаб. 8](labs_info/lab8_theory.md).** Тэма: адзін модуль Python на кампанент з агульным інтэрфейсам `Component.run(arg, dry_run)`, знойдзены праз `importlib`; Excel, браўзер, медыяплэер, Блакнот (COM і ctypes `FindWindowW`/`WM_SETTEXT`/`SetWindowTextW` у Windows; AppleScript для Excel, QuickTime Player і TextEdit у macOS), памер файла, пусты файл, бягучы каталог, загаловак акна; WAV з мелодыяй, запісаны праз `wave`. Ключавыя словы: `importlib`, `pkgutil.iter_modules`, `win32com.client.Dispatch`, `FindWindowExW`, `SendMessageW(WM_SETTEXT)`, `osascript`, `dry_run`.
- **[Лаб. 9](labs_info/lab9_theory.md).** Тэма: `.pyx` + `setup.py`/`cythonize`/`pyximport`; тыпы C у `addition` (int адсякае рэчаісныя лікі і перапаўняецца на 2³¹); `cdef` і `cpdef` у лікавым інтэграванні (×98); ураўненне цеплаправоднасці на тыпізаваных memoryview, cProfile і `cython -a` (4,8 с → 4,2 мс). Ключавыя словы: `cdef`, `cpdef`, `double[:, ::1]`, `boundscheck(False)`, `wraparound(False)`, `build_ext --inplace`.
- **[Лаб. 10](labs_info/lab10_theory.md).** Тэма: `zope.interface`: кантракты (`Interface`, `Attribute`), `@implementer`, `verifyClass`/`verifyObject`, адаптары для састарэлых класаў (SMS `deliver`, `send_text`, `ExternalBot`), рэестр `Components` з `getAdapter`/`queryAdapter`, іменаваныя, множныя і падпісныя адаптары. Ключавыя словы: `providedBy`, `implementedBy`, `registerAdapter(required=, provided=)`, `ComponentLookupError`, `adapter_hooks`.

</details>

<details>
<summary>Усе каманды запуску</summary>

| Каманда | Што робіць |
| --- | --- |
| `python main.py` | GUI-лаўнчар |
| `python main.py --lab 1` | кансольная серыялізацыя + сетка |
| `python main.py --lab 1 --gui` | толькі акно лаб. 1 |
| `python main.py --lab 2` | кансольны COM-калькулятар: рэгістрацыя, выклік, памылкі |
| `python main.py --lab 2 --gui` | толькі акно лаб. 2 |
| `python main.py --lab 3` | кансольны Brython: лікавыя метады, сайт, старонка ў безгаловым браўзеры |
| `python main.py --lab 3 --gui` | акно лаб. 3: сайт у ўбудаваным вэб-праглядзе |
| `python main.py --lab 4` | кансольны Jython: прыклады Java ⇄ Python, праверкі праграмы з меню |
| `python main.py --lab 4 --gui` | акно лаб. 4: папярэдні прагляд, кнопкі вокнаў Swing |
| `python main.py --lab 5` | кансольны JSP: сабраць `lab5.war`, запусціць Tomcat, праверыць кожную старонку |
| `python main.py --lab 5 --gui` | акно лаб. 5: JSP-праграма ва ўбудаваным вэб-праглядзе |
| `python main.py --lab 6` | кансольны галасавы сервер: выбарка TTS, класіфікатар, патокі, дыялог |
| `python main.py --lab 6 --gui` | акно лаб. 6: запіс, прайграванне, пытанне серверу, вэб-старонка |
| `python main.py --lab 7` | кансольны Python ⇄ C#: навучанне + экспарт ONNX, вывад у C#, перакрыжаваная энтрапія, абодва масты |
| `python main.py --lab 7 --gui` | акно лаб. 7: адна кветка ў Python і C#, чатыры выклікі |
| `python -m lab7.iris` | навучыць IrisNet і запісаць `artifacts/lab7/iris_model.onnx` + `iris_scaler.json` |
| `python main.py --lab 8` | кансольныя кампаненты: пошук, файлавыя кампаненты і каталогі, прагоны `dry_run`, галіны Windows/Linux (сапраўдныя запускі толькі з `LAB8_LAUNCH=1`) |
| `python main.py --lab 8 --gui` | акно лаб. 8: 8 кампанентаў з полем аргумента, Run / Dry run, кейсы |
| `LAB8_LAUNCH=1 python -m lab8.runner` | тое самае, з адкрыццём Excel, Safari, QuickTime Player і TextEdit (кожнае закрываецца пасля прагону) |
| `python main.py --lab 9` | кансольны Cython: складанне, інтэграл, ураўненне цеплаправоднасці, замеры |
| `python main.py --lab 9 --gui` | акно лаб. 9: складанне ў чатырох версіях, інтэграл для абранага N, поле тэмпературы на Python і Cython |
| `python lab9/setup.py build_ext --inplace` | сабраць пашырэнні Cython (`python -m lab9.build` робіць гэта, толькі калі `.so` састарэў) |
| `python -m lab9.heat` | чыста пітонаўскі скрыпт цеплаправоднасці (`python -m cProfile -s cumtime -m lab9.heat`) |
| `python main.py --lab 10` | кансольныя інтэрфейсы і адаптары: вывад з метадычкі, EmailNotifier, другі састарэлы API, памылкі рэестра, пратакол zope5 |
| `python main.py --lab 10 --gui` | акно лаб. 10: адпраўка праз рэестр, табліца адаптараў, кейсы |
| `python -m lab10.lab_notifications` | чатыры радкі з метадычкі |
| `python -m lab3.server` | сайт на Brython: `http://127.0.0.1:8030/` |
| `python -m lab5.server` | Tomcat з лаб. 5: `http://127.0.0.1:8040/lab5/` |
| `python -m lab6.server` | галасавы сервер: `http://127.0.0.1:8050/` |
| `python -m lab6.client` | запісаць 4 с, распазнаць, спытаць, прайграць адказ (`--wav f.wav`, `--text "..."`) |
| `python main.py --extra rpc` | XML-RPC add/mul/inspect (`--gui` — акно) |
| `python main.py --extra wxui` | акно з панэллю інструментаў wxPython |
| `python main.py --extra reflection` | рэфлексія + мост (`--gui` — акно) |
| `python main.py --all` | усе кансольныя дэма |
| `python -m lab1.reader artifacts/student.json` | «іншая праграма» для лаб. 1 |
| `python -m unittest tests.test_labs -v` | тэсты |

</details>

Метадычкі: [`docs/`](docs/), [`1OKT_2026/`](1OKT_2026/). Лаб. 4 запускае скрыпты Jython камандай `java -jar tools/jython-standalone-2.7.3.jar`; Java шукаецца ў `JAVA_HOME`, `/Library/Java/JavaVirtualMachines` і `PATH` (jar можна замяніць праз `JYTHON_JAR`, браўзер для лаб. 3 — праз `CHROME`). Лаб. 5 выкарыстоўвае `tools/apache-tomcat-9.0.122` (замяняецца праз `CATALINA_HOME`); Tomcat 8.5.5 з метадычкі не кампілюе JSP на JDK 17. Без Java або jar кейсы лаб. 4 прапускаюцца; без браўзера на Chromium працуюць толькі кейсы лаб. 3 без старонкі ў браўзеры. Для Tomcat `python scripts/fetch_runtimes.py` патрабуе JDK (напрыклад, Temurin 17), для лаб. 7 спампоўвае .NET SDK 10.

Адпраўка выявы (лаб. 1):

- **pickle**: `Student.photo.data` — сырыя байты WebP.
- **JSON**: `photo.data` — base64 плюс `mime` і `filename`. Прымаюцца data URL выгляду `data:image/webp;base64,...`.
- **Сетка**: 4 байты даўжыні (big-endian) + 8 байт назвы фармату + даныя. Абрэзка `recv(1024)` з метадычкі не ўзнікае.

Голас (лаб. 6):

- Сінтэз маўлення: `say` у macOS (адразу WAV 16 кГц), у астатніх сістэмах pyttsx3. Першае пытанне будуе 288 навучальных WAV і навучае класіфікатар (каля дзвюх хвілін), далей выкарыстоўваецца `artifacts/lab6/model.pkl`.
- Запісы: `artifacts/lab6/client/` (акно і кансольны кліент), `artifacts/lab6/recordings/` (загружаныя, браўзер). macOS пры першым запісе просіць доступ да мікрафона.
- Распазнаванне маўлення ідзе праз бясплатны Google Web Speech API; без сеткі сам запіс класіфікуецца на серверы.

Python ⇄ C# (лаб. 7):

- .NET SDK 10 (LTS) ляжыць у `tools/dotnet` (або `DOTNET_ROOT`, або `dotnet` з `PATH`); праекты C# з `lab7/csharp/` збіраюцца ў `artifacts/lab7/dotnet/` з `--artifacts-path`.
- `dotnet "artifacts/lab7/dotnet/bin/IrisOnnxInference/release/IrisOnnxInference.dll" 6.7 3.0 5.2 2.3` запускае мадэль без Python; `--batch artifacts/lab7/iris_test.json` прагоньвае тэставую выбарку.
- `PythonHost` убудоўвае інтэрпрэтатар з venv: `lab7/dotnet.py` перадае `PYTHONNET_PYDLL` (libpython3.12), `PYTHONHOME` і `PYTHONPATH`.

Кампаненты (лаб. 8):

- Кожны кампанент падтрымлівае `dry_run=True`: вяртае дакладную каманду або AppleScript і нічога не запускае; `system="Windows"` паказвае галіну Windows на Mac.
- Сапраўдныя запускі патрабуюць `LAB8_LAUNCH=1`; праграма, запушчаная кейсам, потым закрываецца, а ўжо працаваўшая працягвае працаваць, і без захавання закрываецца толькі ўласны дакумент кейса. macOS можа пры першым запуску запытаць доступ да Automation.
- Галіна Windows (COM Excel, `FindWindowW`/`WM_SETTEXT`/`SetWindowTextW`, `wmplayer.exe`) напісана, але запускалася толькі як тэкст `dry_run`.

Cython (лаб. 9):

- Патрэбны кампілятар C (інструменты каманднага радка Xcode ў macOS). `lab9/build.py: ensure_built()` збірае `lab9/*.pyx` у `lab9/*.so` (у git-ignore), калі файла няма або ён старэйшы за `.pyx`; `.c` і HTML ад `cython -a` трапляюць у `artifacts/lab9/c`.
- `bottle.dat` з метадычкі не прыкладзены: `lab9/heat.py` запісвае замену (бутэлька 200 × 200) у `artifacts/lab9/bottle.dat`.

Інтэрфейсы і адаптары (лаб. 10): патрэбны толькі `zope.interface`; часткі лекцыі, дзе выкарыстоўваецца `zope.component`, працуюць на лакальным рэестры `Components()`.

## Структура

```
main.py            кропка ўваходу: лаўнчар, кансольныя запускі, дапаўненні
lab1/ … lab10/     пакет на кожную работу (runner.py, cases.py, gui.py, код работы)
lab1/extras/       rpc, wxui, reflection
ui/                GUI-лаўнчар
helpers/ configs/  агульныя функцыі і шляхі
scripts/           make_assets, fetch_runtimes, скрыншоты
tests/             unit-тэсты
labs_info/         тэорыя па работах
reports/           справаздачы: Markdown, LaTeX, PDF, скрыншоты
docs/ 1OKT_2026/   метадычкі курса
assets/            узоры і іконкі
```
