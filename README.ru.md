![Обложка: объект Student превращается в 76 байт JSON и отправляется как 4 байта длины, 8 байт имени формата и данные](.github/assets/cover.ru.svg)

[English](README.md) · **Русский** · [Беларуская](README.be.md)

<p align="center">
  <a href="reports/">Отчёты</a> ·
  <a href="labs_info/">Теория лабораторных</a> ·
  <a href="docs/">Материалы курса</a> ·
  <a href="1OKT_2026/">Методички 2026</a> ·
  <a href="lab1/extras/">Дополнения к лаб. 1</a>
</p>

Лабораторные работы по курсу **«Технологии компонентного программирования»**, магистратура БГУИР (факультет компьютерных систем и сетей, ПОИТ, ПИ), 2026. Python 3.12, окна на wxPython и запуск из командной строки; часть работ использует Java (Jython, JSP на Tomcat) и C# (.NET). Курс идёт от объекта и его байтов к вызову удалённого модуля: сериализовать объект и передать по сети, опубликовать COM-сервер, соединить Python с Java и C#, запускать приложения из компонентов, ускорять код Cython, описывать контракты через `zope.interface` и исследовать класс во время выполнения.

Руководитель: **Олег Герман**, кандидат наук, доцент, каф. ИТАС. Студент: **Артем Лебедевич**.

## Лабораторные

| № | Работа | Что внутри | Документы |
| --- | --- | --- | --- |
| 1 | Сериализация и десериализация | pickle и JSON, файлы, TCP с префиксом длины, снимок GUI-формы, WebP как байты и base64 | [код](lab1/) · [теория](labs_info/lab1_theory.md) · [отчёт](reports/lab1/lab1_report.pdf) |
| 2 | COM-сервер | COM-класс калькулятора, регистрация, активация вне процесса, клиенты: wx-клавиатура, Excel, HTML | [код](lab2/) · [теория](labs_info/lab2_theory.md) · [отчёт](reports/lab2/lab2_report.pdf) |
| 3 | Brython | Python на веб-странице: корни многочлена, прогноз линейной регрессии, оптимум функции | [код](lab3/) · [теория](labs_info/lab3_theory.md) · [отчёт](reports/lab3/lab3_report.pdf) |
| 4 | Jython | Java-классы из Python, Swing-приложение с меню: две картинки и синусоида | [код](lab4/) · [теория](labs_info/lab4_theory.md) · [отчёт](reports/lab4/lab4_report.pdf) |
| 5 | JSP | JSP-страницы и JavaBeans на Tomcat: курсы валют, PNG, нарисованный страницей, переводчик, сайт | [код](lab5/) · [теория](labs_info/lab5_theory.md) · [отчёт](reports/lab5/lab5_report.pdf) |
| 6 | Потоковый голосовой сервер | потоки изображений и WAV на `http.server`, запись, распознавание речи, классификатор MFCC + SVM | [код](lab6/) · [теория](labs_info/lab6_theory.md) · [отчёт](reports/lab6/lab6_report.pdf) |
| 7 | Python ⇄ C# | PyTorch → ONNX → ONNX Runtime в .NET, кросс-энтропия, Python.NET в обе стороны, процесс с JSON | [код](lab7/) · [теория](labs_info/lab7_theory.md) · [отчёт](reports/lab7/lab7_report.pdf) |
| 8 | Компоненты, запускающие приложения | один модуль на компонент, поиск через `importlib`: Excel, браузер, медиаплеер, Блокнот, размер файла, пустой файл, текущий каталог, заголовок окна | [код](lab8/) · [теория](labs_info/lab8_theory.md) · [отчёт](reports/lab8/lab8_report.pdf) |
| 9 | Cython | `.pyx` + `cythonize`, типы C, `cdef`/`cpdef`, типизированные memoryview, cProfile и `cython -a` | [код](lab9/) · [теория](labs_info/lab9_theory.md) · [отчёт](reports/lab9/lab9_report.pdf) |
| 10 | Интерфейсы и адаптеры | `zope.interface`: контракты, `@implementer`, `verifyObject`, адаптеры для унаследованных классов, реестр `Components` | [код](lab10/) · [теория](labs_info/lab10_theory.md) · [отчёт](reports/lab10/lab10_report.pdf) |

Дополнения к лаб. 1 в [`lab1/extras/`](lab1/extras/) (описаны в отчёте по лаб. 1):

| Дополнение | Что внутри | Документы |
| --- | --- | --- |
| `rpc` | XML-RPC сервер, клиенты на Python и Java, XML-RPC против REST и CGI | [теория](labs_info/lab1_extra_rpc_theory.md) · [отчёт](reports/lab1_extra_rpc_report.md) |
| `wxui` | wxPython: панель инструментов, WebView, календарь, Office, PDF | [теория](labs_info/lab1_extra_wxui_theory.md) · [отчёт](reports/lab1_extra_wxui_report.md) |
| `reflection` | динамический `Student`, `inspect`, методы во время выполнения, мост Java → Python | [теория](labs_info/lab1_extra_reflection_theory.md) · [отчёт](reports/lab1_extra_reflection_report.md) |

Каждый отчёт есть и в Markdown в [`reports/`](reports/) (`labN_report.md`), и в виде исходника LaTeX рядом с PDF.

## Быстрый старт

Нужен Python 3.12 (колёс wxPython для 3.14 пока нет).

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
python scripts/make_assets.py
python scripts/fetch_runtimes.py   # Brython (лаб. 3), jar Jython (лаб. 4), Tomcat 9 (лаб. 5, нужен JDK), .NET SDK (лаб. 7)
python main.py                     # GUI-лаунчер
```

| Команда | Что делает |
| --- | --- |
| `python main.py --lab N` | демо работы `N` (от 1 до 10) в консоли |
| `python main.py --lab N --gui` | окно работы `N`; в каждом окне есть список **Cases**: **Run** или **All** покрывает задание |
| `python main.py --extra rpc` / `wxui` / `reflection` | дополнение к лаб. 1 (`--gui` — окно) |
| `python main.py --all` | консольные демо всех работ и дополнений |
| `python -m lab3.server` | сайт на Brython: `http://127.0.0.1:8030/` |
| `python -m lab5.server` | Tomcat с JSP-приложением: `http://127.0.0.1:8040/lab5/` |
| `python -m lab6.server` | голосовой сервер: `http://127.0.0.1:8050/` |
| `python -m lab7.iris` | обучить IrisNet и записать `artifacts/lab7/iris_model.onnx` и `iris_scaler.json` |
| `LAB8_LAUNCH=1 python -m lab8.runner` | компоненты по-настоящему запускают Excel, браузер, медиаплеер и текстовый редактор (без переменной — пробный прогон) |
| `python lab9/setup.py build_ext --inplace` | собрать расширения Cython |
| `python -m unittest tests.test_labs -v` | тесты (`tests/test_lab8.py`, `test_lab9.py`, `test_lab10.py` — поздние работы) |

## Заметки

- **Лаб. 1:** сообщение в TCP — это 4 байта длины (big-endian), 8 байт имени формата и данные, поэтому усечение `recv(1024)` из методички невозможно. В JSON фото хранится как base64 вместе с `mime` и `filename`.
- **Лаб. 4, 5:** Java ищется в `JAVA_HOME`, `/Library/Java/JavaVirtualMachines` и `PATH`; используется Tomcat 9, потому что Tomcat 8.5 из методички не компилирует JSP на JDK 17. Без Java случаи лаб. 4 пропускаются.
- **Лаб. 6:** первый вопрос строит обучающую выборку TTS и обучает классификатор (около двух минут); распознавание речи идёт через бесплатный Google Web Speech API.
- **Лаб. 8:** ветка Windows (COM Excel, `FindWindowW`/`WM_SETTEXT`, `wmplayer.exe`) запускалась только как текст пробного прогона; на macOS настоящие запуски идут через AppleScript.
- **Лаб. 9:** нужен компилятор C; `bottle.dat` из методички не приложен, `lab9/heat.py` создаёт замену.

## Подробности

Цели курса:

1. Сериализовать собственный объект и изображение, восстановить их в другом процессе и по TCP.
2. Опубликовать калькулятор как COM-сервер и вызвать его из окна, Excel и веб-страницы.
3. Написать клиентский сайт на Python (Brython): корни многочлена, прогноз линейной регрессии, оптимум функции.
4. Связать Java и Python (Jython): использовать классы Java из Python, нарисовать две картинки и синусоиду из меню Swing.
5. Написать JSP-страницы на Tomcat: курсы доллара и евро, PNG, нарисованный страницей, переводчик английский ⇄ русский, сайт, отправленный через `PrintWriter`.
6. Стримить изображения и WAV из `http.server`; записать вопрос, распознать его, классифицировать на сервере по MFCC и ответить WAV.
7. Обучить сеть в PyTorch, запустить её в C# через ONNX с тем же нормировщиком; вызвать Python из C# и C# из Python.
8. Написать восемь компонентов, по модулю на каждый, которые запускают Excel, браузер, медиаплеер и Блокнот и работают с файлами и заголовками окон.
9. Ускорить Python с помощью Cython: типизированное сложение, численное интегрирование на `cdef`/`cpdef`, уравнение теплопроводности на memoryview.
10. Описать контракты через `zope.interface`, адаптировать устаревший SMS-класс к `INotifier` и искать адаптеры в реестре.
11. Дополнения: вызвать функцию в другом процессе, собрать настольное приложение из виджетов wx, исследовать и менять класс во время выполнения.

Как связаны лабораторные:

```
Лаб. 1: объект ↔ байты ↔ сеть
  ├──► дополнение rpc: байты становятся вызовом метода
  │      └──► дополнение reflection: имя метода — строка, разрешается во время выполнения
  └──► Лаб. 2: вызов уходит в зарегистрированный компонент (COM)

дополнение wxui: GUI-компоненты, которые использует каждое окно
```

<details>
<summary>Теория по лабораторным: тема и ключевые слова</summary>

- **[Лаб. 1](labs_info/lab1_theory.md).** Тема: pickle / JSON, файлы, TCP, снимок GUI, WebP и base64. Ключевые слова: поток байт, `dump`/`load`, префикс длины, data URL.
- **[Лаб. 2](labs_info/lab2_theory.md).** Тема: COM-класс калькулятора, регистрация, активация вне процесса, клиенты (клавиатура на wx, Excel, HTML). Ключевые слова: ProgID, CLSID, LocalServer32, `IDispatch`, HRESULT.
- **[Лаб. 3](labs_info/lab3_theory.md).** Тема: скрипты Python в HTML-странице, события DOM, canvas, один и тот же численный модуль в браузере и в CPython. Ключевые слова: `brython()`, `browser.document`, `bind`, `pythonpath`.
- **[Лаб. 4](labs_info/lab4_theory.md).** Тема: Java ⇄ Python на JVM, подкласс Java-класса на Python, меню Swing, `paintComponent`, `PythonInterpreter`. Ключевые слова: `jython-standalone.jar`, `sys.path.append(jar)`, `JFrame`, `JMenuBar`, `Graphics2D`.
- **[Лаб. 5](labs_info/lab5_theory.md).** Тема: JSP-страницы и JavaBeans на Tomcat, war, собранный `javac` и `jar`, ответы в HTML и PNG. Ключевые слова: `<%! %>`, `<%= %>`, `jsp:useBean`, `scope="session"`, `ImageIO.write`, `response.getWriter()`.
- **[Лаб. 6](labs_info/lab6_theory.md).** Тема: стриминг через `http.server` (PNG, `multipart/x-mixed-replace`, WAV с `Range`), микрофон → WAV → колонки, речь в текст, обучающая выборка TTS, намерения по MFCC + SVM. Ключевые слова: `wfile.write` частями, `206 Partial Content`, `sounddevice`, `recognize_google`, `librosa.feature.mfcc`, `SVC`.
- **[Лаб. 7](labs_info/lab7_theory.md).** Тема: IrisNet в PyTorch → `iris_model.onnx` → `Microsoft.ML.OnnxRuntime`, нормировщик и типы согласованы в C#, перекрёстная энтропия, Python.NET (CPython в .NET, CoreCLR в Python), `Process` + JSON. Ключевые слова: `torch.onnx.export`, `dynamic_shapes`, `InferenceSession`, `DenseTensor<float>`, `Py.GIL()`, `load("coreclr")`, `clr.AddReference`.
- **[Лаб. 8](labs_info/lab8_theory.md).** Тема: один модуль Python на компонент с общим интерфейсом `Component.run(arg, dry_run)`, найденный через `importlib`; Excel, браузер, медиаплеер, Блокнот (COM и ctypes `FindWindowW`/`WM_SETTEXT`/`SetWindowTextW` в Windows; AppleScript для Excel, QuickTime Player и TextEdit в macOS), размер файла, пустой файл, текущий каталог, заголовок окна; WAV с мелодией, записанный через `wave`. Ключевые слова: `importlib`, `pkgutil.iter_modules`, `win32com.client.Dispatch`, `FindWindowExW`, `SendMessageW(WM_SETTEXT)`, `osascript`, `dry_run`.
- **[Лаб. 9](labs_info/lab9_theory.md).** Тема: `.pyx` + `setup.py`/`cythonize`/`pyximport`; типы C в `addition` (int обрезает вещественные и переполняется на 2³¹); `cdef` и `cpdef` в численном интегрировании (×98); уравнение теплопроводности на типизированных memoryview, cProfile и `cython -a` (4,8 с → 4,2 мс). Ключевые слова: `cdef`, `cpdef`, `double[:, ::1]`, `boundscheck(False)`, `wraparound(False)`, `build_ext --inplace`.
- **[Лаб. 10](labs_info/lab10_theory.md).** Тема: `zope.interface`: контракты (`Interface`, `Attribute`), `@implementer`, `verifyClass`/`verifyObject`, адаптеры для устаревших классов (SMS `deliver`, `send_text`, `ExternalBot`), реестр `Components` с `getAdapter`/`queryAdapter`, именованные, множественные и подписные адаптеры. Ключевые слова: `providedBy`, `implementedBy`, `registerAdapter(required=, provided=)`, `ComponentLookupError`, `adapter_hooks`.

</details>

<details>
<summary>Все команды запуска</summary>

| Команда | Что делает |
| --- | --- |
| `python main.py` | GUI-лаунчер |
| `python main.py --lab 1` | консольная сериализация + сеть |
| `python main.py --lab 1 --gui` | только окно лаб. 1 |
| `python main.py --lab 2` | консольный COM-калькулятор: регистрация, вызов, ошибки |
| `python main.py --lab 2 --gui` | только окно лаб. 2 |
| `python main.py --lab 3` | консольный Brython: численные методы, сайт, страница в безголовом браузере |
| `python main.py --lab 3 --gui` | окно лаб. 3: сайт во встроенном веб-просмотре |
| `python main.py --lab 4` | консольный Jython: примеры Java ⇄ Python, проверки приложения с меню |
| `python main.py --lab 4 --gui` | окно лаб. 4: предпросмотр, кнопки окон Swing |
| `python main.py --lab 5` | консольный JSP: собрать `lab5.war`, запустить Tomcat, проверить каждую страницу |
| `python main.py --lab 5 --gui` | окно лаб. 5: JSP-приложение во встроенном веб-просмотре |
| `python main.py --lab 6` | консольный голосовой сервер: выборка TTS, классификатор, потоки, диалог |
| `python main.py --lab 6 --gui` | окно лаб. 6: запись, воспроизведение, вопрос серверу, веб-страница |
| `python main.py --lab 7` | консольный Python ⇄ C#: обучение + экспорт ONNX, вывод в C#, перекрёстная энтропия, оба моста |
| `python main.py --lab 7 --gui` | окно лаб. 7: один цветок в Python и C#, четыре вызова |
| `python -m lab7.iris` | обучить IrisNet и записать `artifacts/lab7/iris_model.onnx` + `iris_scaler.json` |
| `python main.py --lab 8` | консольные компоненты: поиск, файловые компоненты и каталоги, прогоны `dry_run`, ветки Windows/Linux (настоящие запуски только с `LAB8_LAUNCH=1`) |
| `python main.py --lab 8 --gui` | окно лаб. 8: 8 компонентов с полем аргумента, Run / Dry run, кейсы |
| `LAB8_LAUNCH=1 python -m lab8.runner` | то же, с открытием Excel, Safari, QuickTime Player и TextEdit (каждое закрывается после прогона) |
| `python main.py --lab 9` | консольный Cython: сложение, интеграл, уравнение теплопроводности, замеры |
| `python main.py --lab 9 --gui` | окно лаб. 9: сложение в четырёх версиях, интеграл для выбранного N, поле температуры на Python и Cython |
| `python lab9/setup.py build_ext --inplace` | собрать расширения Cython (`python -m lab9.build` делает это, только если `.so` устарел) |
| `python -m lab9.heat` | чисто питоновский скрипт теплопроводности (`python -m cProfile -s cumtime -m lab9.heat`) |
| `python main.py --lab 10` | консольные интерфейсы и адаптеры: вывод из методички, EmailNotifier, второй устаревший API, ошибки реестра, протокол zope5 |
| `python main.py --lab 10 --gui` | окно лаб. 10: отправка через реестр, таблица адаптеров, кейсы |
| `python -m lab10.lab_notifications` | четыре строки из методички |
| `python -m lab3.server` | сайт на Brython: `http://127.0.0.1:8030/` |
| `python -m lab5.server` | Tomcat с лаб. 5: `http://127.0.0.1:8040/lab5/` |
| `python -m lab6.server` | голосовой сервер: `http://127.0.0.1:8050/` |
| `python -m lab6.client` | записать 4 с, распознать, спросить, воспроизвести ответ (`--wav f.wav`, `--text "..."`) |
| `python main.py --extra rpc` | XML-RPC add/mul/inspect (`--gui` — окно) |
| `python main.py --extra wxui` | окно с панелью инструментов wxPython |
| `python main.py --extra reflection` | рефлексия + мост (`--gui` — окно) |
| `python main.py --all` | все консольные демо |
| `python -m lab1.reader artifacts/student.json` | «другое приложение» для лаб. 1 |
| `python -m unittest tests.test_labs -v` | тесты |

</details>

Методички: [`docs/`](docs/), [`1OKT_2026/`](1OKT_2026/). Лаб. 4 запускает скрипты Jython командой `java -jar tools/jython-standalone-2.7.3.jar`; Java ищется в `JAVA_HOME`, `/Library/Java/JavaVirtualMachines` и `PATH` (jar можно заменить через `JYTHON_JAR`, браузер для лаб. 3 — через `CHROME`). Лаб. 5 использует `tools/apache-tomcat-9.0.122` (заменяется через `CATALINA_HOME`); Tomcat 8.5.5 из методички не компилирует JSP на JDK 17. Без Java или jar кейсы лаб. 4 пропускаются; без браузера на Chromium работают только кейсы лаб. 3 без страницы в браузере. Для Tomcat `python scripts/fetch_runtimes.py` требует JDK (например, Temurin 17), для лаб. 7 скачивает .NET SDK 10.

Отправка изображения (лаб. 1):

- **pickle**: `Student.photo.data` — сырые байты WebP.
- **JSON**: `photo.data` — base64 плюс `mime` и `filename`. Принимаются data URL вида `data:image/webp;base64,...`.
- **Сеть**: 4 байта длины (big-endian) + 8 байт названия формата + данные. Обрезка `recv(1024)` из методички не возникает.

Голос (лаб. 6):

- Синтез речи: `say` в macOS (сразу WAV 16 кГц), в остальных системах pyttsx3. Первый вопрос строит 288 обучающих WAV и обучает классификатор (около двух минут), дальше используется `artifacts/lab6/model.pkl`.
- Записи: `artifacts/lab6/client/` (окно и консольный клиент), `artifacts/lab6/recordings/` (загруженные, браузер). macOS при первой записи запрашивает доступ к микрофону.
- Распознавание речи идёт через бесплатный Google Web Speech API; без сети сама запись классифицируется на сервере.

Python ⇄ C# (лаб. 7):

- .NET SDK 10 (LTS) лежит в `tools/dotnet` (либо `DOTNET_ROOT`, либо `dotnet` из `PATH`); проекты C# из `lab7/csharp/` собираются в `artifacts/lab7/dotnet/` с `--artifacts-path`.
- `dotnet "artifacts/lab7/dotnet/bin/IrisOnnxInference/release/IrisOnnxInference.dll" 6.7 3.0 5.2 2.3` запускает модель без Python; `--batch artifacts/lab7/iris_test.json` прогоняет тестовую выборку.
- `PythonHost` встраивает интерпретатор из venv: `lab7/dotnet.py` передаёт `PYTHONNET_PYDLL` (libpython3.12), `PYTHONHOME` и `PYTHONPATH`.

Компоненты (лаб. 8):

- Каждый компонент поддерживает `dry_run=True`: возвращает точную команду или AppleScript и ничего не запускает; `system="Windows"` показывает ветку Windows на Mac.
- Настоящие запуски требуют `LAB8_LAUNCH=1`; приложение, запущенное кейсом, потом закрывается, а уже работавшее продолжает работать, и закрывается без сохранения только собственный документ кейса. macOS может при первом запуске запросить доступ к Automation.
- Ветка Windows (COM Excel, `FindWindowW`/`WM_SETTEXT`/`SetWindowTextW`, `wmplayer.exe`) написана, но запускалась только как текст `dry_run`.

Cython (лаб. 9):

- Нужен компилятор C (инструменты командной строки Xcode в macOS). `lab9/build.py: ensure_built()` собирает `lab9/*.pyx` в `lab9/*.so` (в git-ignore), если файла нет или он старше `.pyx`; `.c` и HTML от `cython -a` попадают в `artifacts/lab9/c`.
- `bottle.dat` из методички не приложен: `lab9/heat.py` записывает замену (бутылка 200 × 200) в `artifacts/lab9/bottle.dat`.

Интерфейсы и адаптеры (лаб. 10): нужен только `zope.interface`; части лекции, где используется `zope.component`, работают на локальном реестре `Components()`.

## Структура

```
main.py            точка входа: лаунчер, консольные запуски, дополнения
lab1/ … lab10/     пакет на каждую работу (runner.py, cases.py, gui.py, код работы)
lab1/extras/       rpc, wxui, reflection
ui/                GUI-лаунчер
helpers/ configs/  общие функции и пути
scripts/           make_assets, fetch_runtimes, скриншоты
tests/             unit-тесты
labs_info/         теория по работам
reports/           отчёты: Markdown, LaTeX, PDF, скриншоты
docs/ 1OKT_2026/   методички курса
assets/            образцы и иконки
```
