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
