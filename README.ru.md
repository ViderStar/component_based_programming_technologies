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
