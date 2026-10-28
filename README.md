# sg-pack-materials

Data-only NeoForge mod: **Silent Gear материалы для модов, уже портированных в модпаке**.
Позволяет делать Silent Gear инструменты, оружие, броню и прочее из материалов сторонних модов.

Материалы — обычные datapack-файлы `data/sgpackmaterials/silentgear_materials/*.json`.
Silent Gear сканирует этот каталог во **всех** namespace (`DataResourceManager.listResources`),
поэтому ID материалов вида `sgpackmaterials:<name>` не конфликтуют с собственными
материалами Silent Gear (`silentgear:*`).

Никакого Java-кода: jar состоит из `META-INF/neoforge.mods.toml` + datapack + переводов.

## Состав (v1.0.0, 59 материалов)

| Мод | Материалы | Источник тегов/предметов |
| --- | --- | --- |
| Applied Energistics 2 | certus_quartz, fluix | `c:gems/certus_quartz`, `c:gems/fluix` |
| Refined Storage | silicon | `c:silicon` |
| The Undergarden | cloggrum, froststeel, forgotten_metal, utherium + дерево smogstem, wigglewood, grongle, ancient_root | `c:ingots/*`, `c:gems/utherium`, `undergarden:*_planks` |
| Regions Unexplored | 23 дерева (alpha…green_bioshroom) | `regions_unexplored:*_planks` (в теге `minecraft:planks`) |
| Modern Industrialization | stainless_steel, chromium, tungsten, iridium | `c:ingots/*` |
| Mekanism Extras | naquadah, cosmic_alloy | `c:ingots/naquadah`, `c:alloys/cosmic` |
| Ender IO (ветка 26.1 — база будущего порта) | conductive_alloy, redstone_alloy, energetic_alloy, vibrant_alloy, pulsating_alloy, dark_steel, soularium, end_steel + 6 кристаллов (ender, vibrant, prescient, enticing, pulsating, weather) + 5 легаси-сплавов про запас (copper_alloy, crystalline_alloy, crystalline_pink_slime, melodic_alloy, stellar_alloy — скрыты до возврата тегов) | `c:ingots/*`, `c:gems/*` (Ender IO ещё не портирован — материалы скрыты, включатся автоматически) |

Mekanism полностью покрыт материалами самого Silent Gear (osmium, refined_obsidian,
refined_glowstone, steel, bronze, lead, tin, uranium — все на `optional_tag`).

Сверка по веткам Ender IO (Team-EnderIO/EnderIO): наборы тегов одинаковы в `1.21.1`,
`26.1` и `26.3`; ветка `26.1` таргетирует ровно MC 26.1.2 + NeoForge 26.1.2.40-beta.
`copper_alloy` и легаси-сплавы 1.12.2 (crystalline, crystalline_pink_slime, melodic,
stellar) удалены upstream — но они всё равно включены на `optional_tag`: пока теги
пусты, материалы скрыты, а если мод обновлением вернёт их, они включатся автоматически
без правок датапака.

## Технические решения

- **Ingredient** — всегда `silentgear:optional_tag` (или точный предмет для дерева):
  при отсутствии тега материал просто не показывается в SG GUI, ошибок нет.
- **Harvest tier** — ванильные теги `minecraft:incorrect_for_{iron,diamond,netherite}_tool`;
  собственных блок-тегов материал-пак не добавляет.
- **Traits** — только существующие в Silent Gear 4.2.3 (`malleable`, `flexible`,
  `lustrous`, `synergistic`, `sturdy`, `brittle`, `polished`, `magnetic`, `fortunate`,
  `void_ward`); условия — пустой массив `conditions: []` либо `material_ratio` не используется.
- **Деревья** — `parent: silentgear:wood`, свойства наследуются от родителя
  (как `wood/oak.json` в самом SG), задаются только ingredient, цвет и перевод.
- **Переводы**: `material.sgpackmaterials.<name>` (и `wood/<name>`) в en_us и ru_ru.

## Сборка

```
./gradlew build   # build/libs/sg-pack-materials-1.0.0.jar
```

Gradle нужен только для упаковки jar; внутри нет классов.

## Как добавить материал

1. Проверьте, что у мода есть общий тег (`c:ingots/<x>`, `c:gems/<x>`) или предмет.
2. Добавьте JSON в `src/main/resources/data/sgpackmaterials/silentgear_materials/`
   (по шаблону существующего файла) + записи в оба lang-файла.
3. Перегенерация не требуется — файлы статичны; проверьте перезагрузкой `/reload`.
