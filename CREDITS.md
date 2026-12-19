# Credits and sources / Источники и атрибуция

**English** · [Русский](#русский)

---

## English

### Geometry

The scene uses an original parametric 3D reconstruction of the **Slava 2414** movement, created specifically for this project.

The model contains 88 selectable objects: a 24 mm main plate, two hollow barrels with springs and arbors, the summing pinion, the gear train, the centre seconds arbor and hand, a Swiss lever escapement with separate pallet stones and supports, a balance with a double roller and an impulse ellipse, a keyless-work (winding) group, an instant-change calendar with 31 internal teeth, and a set of 21 functional ruby jewels.

The balance and lever are animated at 2.5 Hz, which corresponds to 18,000 beats per hour. The escape wheel advances in 12° half-steps five times per second, the centre seconds arbor turns at 6°/s, and the calendar jumps by 1/31 of a revolution. The remaining rotation speeds were chosen for clarity of demonstration and do not represent exact gear ratios.

Additionally, 16 rotation axes and four fixed lever pivots were verified. Axis centres coincide with the centres of the corresponding wheels; the added axes pass through the plate and bridges without intersections. The barrel bottoms have holes for the fixed arbors. The minute pinion and the hour wheel use central tubes, and the date ring is centred on its circumference and needs no separate axis.

The audit also covered the coaxiality of the lever and its supports, free passage of the seconds arbor through the hollow hand wheels, the absence of intersections between the lever, the double roller and the ellipse, and the separate supports of the lever and the escape wheel. Over a full cycle the alternate locking of the entry and exit pallets was checked: both work together only during a short transition phase, and the ellipse touches the lever during unlocking phases.

> **Accuracy disclaimer.** This is a visual and kinematic reconstruction based on photographs, **not** factory CAD, a production model or a repair dimension chain. Tooth counts of some wheels, minor dimensions and working angles are engineering assumptions.

### Sources about the movement

- Photographs and family specifications: <https://17jewels.info/movements/s/slava/slava-2414/>
- Disassembly photos and a dial variant: <https://mysku.club/blog/diy/81961.html>
- Kinematic diagram and disassembly order: <http://book-online.com.ua/read.php?book=1096&page=12>
- Movement specifications: <https://chasogolik.ru/slava-2414/>
- Instant calendar mechanism: <https://www.elremont.ru/clock/clock_rem6.php>

### Third-party components and licenses

| Component | Purpose | License |
| --- | --- | --- |
| [Three.js](https://threejs.org/) | 3D rendering | MIT |
| [Vite](https://vite.dev/) | Build tool | MIT |
| [Draco](https://google.github.io/draco/) | Geometry decompression (local decoder in `public/draco/`) | Apache-2.0 |
| Noto Sans, Noto Serif (Google / Noto Project) | Fonts (local files in `public/fonts/`) | SIL Open Font License 1.1 |

"Slava" is a historical brand name. This project is an independent educational reconstruction and is not affiliated with the manufacturer.

---

## Русский

### Геометрия

Сцена использует оригинальную параметрическую 3D-реконструкцию калибра **Слава 2414**, созданную специально для этого проекта.

Модель содержит 88 выбираемых объектов: платину диаметром 24 мм, два полых заводных барабана с пружинами и осями, суммирующий триб, колёсную систему, центральную секундную ось и стрелку, швейцарский анкерный спуск с отдельными паллетами и опорами, баланс с двойным роликом и эллипсом, ремонтуар, мгновенный календарь с 31 внутренним зубом и комплект из 21 функционального рубинового камня.

Баланс и вилка анимируются с частотой 2,5 Гц, что соответствует 18 000 полуколебаниям в час. Анкерное колесо делает полушаг 12° пять раз в секунду, центральная секундная ось вращается со скоростью 6°/с. Календарь переключается на 1/31 оборота. Остальные скорости вращения выбраны для наглядности и не представляют точные передаточные отношения.

Дополнительно проверены 16 осей вращения и четыре неподвижные оси рычагов. Центры осей совпадают с центрами соответствующих колёс; новые оси проходят через платину и мосты без пересечений. Днища барабанов получили отверстия под неподвижные оси. Минутный триб и часовое колесо используют центральные трубки, числовое кольцо даты центрируется по окружности и отдельной оси не требует.

При аудите проверены соосность вилки и её опор, свободный проход секундной оси через полые стрелочные колёса, отсутствие пересечений вилки с двойным роликом и эллипсом, а также раздельные опоры вилки и анкерного колеса. На полном цикле проверено поочерёдное запирание входной и выходной паллет: обе работают только в короткой переходной фазе, а эллипс контактирует с вилкой в фазах разблокировки.

> **Оговорка о точности.** Это визуальная и кинематическая реконструкция по фотографиям, **а не** заводской CAD, производственная модель или ремонтная размерная цепочка. Числа зубьев части колёс, мелкие размеры и рабочие углы являются инженерными допущениями.

### Источники сведений о калибре

- Фотографии калибра и характеристики семейства: <https://17jewels.info/movements/s/slava/slava-2414/>
- Фотографии разборки и вариант циферблата: <https://mysku.club/blog/diy/81961.html>
- Кинематическая схема и порядок разборки: <http://book-online.com.ua/read.php?book=1096&page=12>
- Паспортные характеристики калибра: <https://chasogolik.ru/slava-2414/>
- Устройство мгновенного календаря: <https://www.elremont.ru/clock/clock_rem6.php>

### Сторонние компоненты и лицензии

| Компонент | Назначение | Лицензия |
| --- | --- | --- |
| [Three.js](https://threejs.org/) | 3D-рендеринг | MIT |
| [Vite](https://vite.dev/) | Сборка | MIT |
| [Draco](https://google.github.io/draco/) | Распаковка геометрии (локальный декодер в `public/draco/`) | Apache-2.0 |
| Noto Sans, Noto Serif (Google / Noto Project) | Шрифты (локальные файлы в `public/fonts/`) | SIL Open Font License 1.1 |

«Слава» — исторический бренд. Проект является независимой учебной реконструкцией и не связан с производителем.
