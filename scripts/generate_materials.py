#!/usr/bin/env python3
"""Generate Silent Gear pack materials for mods already ported in the modpack.

Creates data/sgpackmaterials/silentgear_materials/*.json plus en_us/ru_ru lang files.
Material IDs live in the sgpackmaterials namespace, so they can never conflict with
Silent Gear's own silentgear:* materials (DataResourceManager scans every namespace).

Sources (verified against each mod's own data):
- Applied Energistics 2:  c:gems/{certus_quartz,fluix}
- Refined Storage:        c:silicon
- The Undergarden:        c:ingots/{cloggrum,froststeel,forgotten_metal}, c:gems/utherium, planks items
- Regions Unexplored:     *_planks items (minecraft:planks tag)
- Modern Industrialization: c:ingots/{stainless_steel,chromium,tungsten,iridium}
- Mekanism Extras:        c:ingots/naquadah, c:alloys/cosmic
- Ender IO (branch 26.1 — the future port base, MC 26.1.2): c:ingots/{conductive_alloy,
  redstone_alloy,energetic_alloy,vibrant_alloy,pulsating_alloy,dark_steel,soularium,end_steel},
  c:gems/{ender_crystal,vibrant_crystal,prescient_crystal,enticing_crystal,pulsating_crystal,weather_crystal}
  (copper_alloy and the legacy 1.12.2 alloys — crystalline, melodic, stellar — were removed
  upstream; they are included anyway on optional_tag so they activate automatically if a
  future Ender IO update restores them)

Only traits that exist in Silent Gear 4.2.3 data (silentgear_traits) are referenced.
Harvest tiers use vanilla incorrect_for_* block tags, so no extra block tags are needed.
Ingredients use silentgear:optional_tag, so a material is simply hidden while its mod
is absent from the runtime (Ender IO is not ported to 26.1.2 yet).
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "src", "main", "resources", "data", "sgpackmaterials", "silentgear_materials")
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "sgpackmaterials", "lang")

TIER_IRON = {"incorrect_blocks_for_tool": "minecraft:incorrect_for_iron_tool"}
TIER_DIAMOND = {"incorrect_blocks_for_tool": "minecraft:incorrect_for_diamond_tool"}
TIER_NETHERITE = {"incorrect_blocks_for_tool": "minecraft:incorrect_for_netherite_tool"}

RNG = {"projectile_accuracy": 1.0, "projectile_speed": 1.0}


def T(name, lvl):
    return {"conditions": [], "level": lvl, "trait": f"silentgear:{name}"}


def tier_block(tier, name_hint, level_hint):
    d = dict(tier)
    d["level_hint"] = level_hint
    d["name"] = name_hint
    return d


def simple_ingredient(tag):
    """tag without the leading '#c:'"""
    return {"neoforge:ingredient_type": "silentgear:optional_tag", "tag": f"#c:{tag}"}


def ns_ingredient(ns, tag):
    """optional_tag in a custom namespace; the tag file is emitted next to the material."""
    return {"neoforge:ingredient_type": "silentgear:optional_tag", "tag": f"#{ns}:{tag}"}


def item_ingredient(item_id):
    return item_id


def metal(name, en, ru, color, tag, tier, level_hint, dur, speed, dmg, armor, *,
          toughness=0.0, enchant=14.0, magic_dmg=0.0, magic_armor=0.0,
          rarity=40.0, atk_speed=0.0, atk_speed_variant=None, charging=0.7,
          main_traits=None, rod_traits=None, tip_props=None, categories=("metal", "intermediate")):
    """Full-stat material (parent silentgear:empty). tag: '#c:'-less tag or item id."""
    main = {
        "armor": float(armor),
        "armor/boots": round(armor * 0.1333, 1),
        "armor/chestplate": round(armor * 0.4, 1),
        "armor/helmet": round(armor * 0.1333, 1),
        "armor/leggings": round(armor * 0.3333, 1),
        "armor_durability": round(dur / 20.0, 1),
        "attack_damage": float(dmg),
        "attack_speed": float(atk_speed),
        "charging_value": float(charging),
        "draw_speed": 0.1,
        "durability": float(dur),
        "enchantment_value": float(enchant),
        "harvest_speed": float(speed),
        "harvest_tier": tier_block(tier, name, level_hint),
        "magic_armor": float(magic_armor),
        "magic_damage": float(magic_dmg),
        "ranged_damage": 0.0,
        "rarity": float(rarity),
    }
    main.update(RNG)
    if toughness:
        main["armor_toughness"] = float(toughness)
    if main_traits:
        main["traits"] = main_traits
    if atk_speed_variant:
        main.update({f"attack_speed/{k}": v for k, v in atk_speed_variant.items()})
    props = {"silentgear:main": main}
    if rod_traits:
        props["silentgear:rod"] = {"traits": rod_traits}
    if tip_props:
        props["silentgear:tip"] = tip_props
    return {"kind": "full", "name": name, "en": en, "ru": ru, "color": color,
            "categories": categories, "ingredient": simple_ingredient(tag), "props": props}


def gem(name, en, ru, color, tag, **kw):
    kw.setdefault("categories", ("gem", "intermediate"))
    return metal(name, en, ru, color, tag, **kw)


def wood(name, en, ru, color, planks_id):
    """Wood material via a per-wood item tag in our namespace.

    DataResourceManager decodes materials against VanillaRegistries (no modded items),
    so a plain item id cannot be resolved at decode time. Each wood gets its own tag
    file data/sgpackmaterials/tags/item/wood/<name>.json containing the planks item;
    tags resolve lazily at runtime, so this works for modded planks.
    """
    return {"kind": "wood", "name": name, "en": en, "ru": ru, "color": color,
            "ingredient": ns_ingredient("sgpackmaterials", f"wood/{name}"),
            "tag_values": [planks_id]}


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
materials = []

# --- Applied Energistics 2 ---
materials.append(gem("certus_quartz", "Certus Quartz", "Истинный кварц", "#FFCDE8E6", "gems/certus_quartz",
                     tier=TIER_IRON, level_hint="2", dur=360, speed=7.0, dmg=2.0, armor=14,
                     enchant=12, rarity=40, atk_speed=0.1, magic_armor=4, charging=1.2,
                     main_traits=[T("lustrous", 1)], rod_traits=[T("brittle", 2)]))
materials.append(gem("fluix", "Fluix", "Флюикс", "#FF7E4FBE", "gems/fluix",
                     tier=TIER_IRON, level_hint="2", dur=480, speed=7.5, dmg=2.5, armor=15,
                     enchant=16, rarity=50, magic_dmg=2, magic_armor=5,
                     main_traits=[T("lustrous", 2)], rod_traits=[T("synergistic", 2)]))
# --- Refined Storage ---
materials.append(gem("silicon", "Silicon", "Кремний", "#FF48484C", "silicon",
                     tier=TIER_IRON, level_hint="2", dur=260, speed=6.0, dmg=1.5, armor=13,
                     enchant=18, rarity=25, atk_speed=0.2,
                     main_traits=[T("flexible", 1)]))
# --- The Undergarden ---
materials.append(metal("cloggrum", "Cloggrum", "Загрязнит", "#FF8E9DAD", "ingots/cloggrum",
                       tier=TIER_IRON, level_hint="2", dur=340, speed=6.5, dmg=2.5, armor=16,
                       rarity=30, categories=("metal", "basic"),
                       main_traits=[T("malleable", 2)]))
materials.append(metal("froststeel", "Froststeel", "Морозосталь", "#FF9FC4DA", "ingots/froststeel",
                       tier=TIER_DIAMOND, level_hint="3", dur=560, speed=8.0, dmg=3.5, armor=18,
                       toughness=1.5, rarity=45,
                       main_traits=[T("malleable", 2), T("sturdy", 1)]))
materials.append(metal("forgotten_metal", "Forgotten Metal", "Забытый металл", "#FFB98E52", "ingots/forgotten_metal",
                       tier=TIER_NETHERITE, level_hint="4", dur=920, speed=9.5, dmg=4.5, armor=22,
                       toughness=3, rarity=70, atk_speed=-0.05, categories=("metal", "advanced"),
                       main_traits=[T("malleable", 3)]))
materials.append(gem("utherium", "Utherium", "Утерий", "#FFE0607C", "gems/utherium",
                     tier=TIER_IRON, level_hint="2", dur=440, speed=7.0, dmg=2.5, armor=15,
                     enchant=14, rarity=45, magic_dmg=3, magic_armor=5,
                     main_traits=[T("lustrous", 2)], rod_traits=[T("brittle", 2)]))
# --- Modern Industrialization ---
materials.append(metal("stainless_steel", "Stainless Steel", "Нержавеющая сталь", "#FFBFCBD4", "ingots/stainless_steel",
                       tier=TIER_DIAMOND, level_hint="3", dur=860, speed=9.0, dmg=4.0, armor=20,
                       toughness=2.5, rarity=55, categories=("metal", "advanced"),
                       main_traits=[T("malleable", 2), T("sturdy", 2)]))
materials.append(metal("chromium", "Chromium", "Хром", "#FFD6E0E8", "ingots/chromium",
                       tier=TIER_DIAMOND, level_hint="3", dur=520, speed=8.0, dmg=3.0, armor=17,
                       toughness=1.5, rarity=45, enchant=16,
                       main_traits=[T("polished", 2)]))
materials.append(metal("tungsten", "Tungsten", "Вольфрам", "#FF5E6672", "ingots/tungsten",
                       tier=TIER_NETHERITE, level_hint="4", dur=1020, speed=9.5, dmg=4.5, armor=21,
                       toughness=3, rarity=65, atk_speed=-0.2, categories=("metal", "advanced")))
materials.append(metal("iridium", "Iridium", "Иридий", "#FFD9E4EC", "ingots/iridium",
                       tier=TIER_NETHERITE, level_hint="4", dur=1150, speed=10.0, dmg=5.0, armor=23,
                       toughness=3.5, rarity=75, categories=("metal", "advanced"),
                       main_traits=[T("malleable", 3)]))
# --- Mekanism Extras ---
materials.append(metal("naquadah", "Naquadah", "Наквадах", "#FF6C5C8E", "ingots/naquadah",
                       tier=TIER_NETHERITE, level_hint="4", dur=1300, speed=10.5, dmg=5.5, armor=24,
                       toughness=4, rarity=85, categories=("metal", "advanced")))
materials.append(metal("cosmic_alloy", "Cosmic Alloy", "Космический сплав", "#FFC77AD8", "alloys/cosmic",
                       tier=TIER_NETHERITE, level_hint="4", dur=1500, speed=11.0, dmg=6.0, armor=25,
                       toughness=4.5, rarity=95, categories=("metal", "advanced"),
                       main_traits=[T("malleable", 3)]))
# --- Ender IO (materials activate automatically once Ender IO is ported) ---
materials.append(metal("conductive_alloy", "Conductive Alloy", "Проводящий сплав", "#FF9F8E7C", "ingots/conductive_alloy",
                       tier=TIER_IRON, level_hint="2", dur=320, speed=6.5, dmg=2.0, armor=15,
                       rarity=30, categories=("metal", "basic"),
                       main_traits=[T("synergistic", 1)]))
materials.append(metal("redstone_alloy", "Redstone Alloy", "Редстоун-сплав", "#FFB03E3E", "ingots/redstone_alloy",
                       tier=TIER_IRON, level_hint="2", dur=250, speed=6.0, dmg=1.5, armor=13,
                       rarity=25, categories=("metal", "basic"),
                       main_traits=[T("malleable", 1)]))
materials.append(metal("energetic_alloy", "Energetic Alloy", "Энергетический сплав", "#FFFFB03E",
                       "ingots/energetic_alloy",
                       tier=TIER_IRON, level_hint="2", dur=480, speed=7.5, dmg=2.5, armor=16,
                       rarity=40, magic_dmg=2, charging=1.1,
                       main_traits=[T("synergistic", 2)]))
materials.append(metal("vibrant_alloy", "Vibrant Alloy", "Яркий сплав", "#FF3EC8B0", "ingots/vibrant_alloy",
                       tier=TIER_DIAMOND, level_hint="3", dur=560, speed=8.0, dmg=3.0, armor=17,
                       rarity=45, magic_armor=5,
                       main_traits=[T("lustrous", 2)]))
materials.append(metal("pulsating_alloy", "Pulsating Alloy", "Пульсирующий сплав", "#FF7EC8DC",
                       "ingots/pulsating_alloy",
                       tier=TIER_DIAMOND, level_hint="3", dur=500, speed=7.5, dmg=2.5, armor=16,
                       rarity=40,
                       main_traits=[T("magnetic", 1)]))
materials.append(metal("dark_steel", "Dark Steel", "Тёмная сталь", "#FF3E3E4C", "ingots/dark_steel",
                       tier=TIER_DIAMOND, level_hint="3", dur=750, speed=7.0, dmg=3.5, armor=19,
                       toughness=2, rarity=55, atk_speed_variant={"axe": -0.15},
                       main_traits=[T("sturdy", 2)]))
materials.append(metal("soularium", "Soularium", "Душа-металл", "#FF4C445C", "ingots/soularium",
                       tier=TIER_DIAMOND, level_hint="3", dur=520, speed=7.0, dmg=3.5, armor=17,
                       rarity=50,
                       main_traits=[T("lustrous", 1)]))
materials.append(metal("end_steel", "End Steel", "Энд-сталь", "#FFC8C8A0", "ingots/end_steel",
                       tier=TIER_NETHERITE, level_hint="4", dur=1050, speed=9.5, dmg=4.5, armor=22,
                       toughness=3, rarity=70, categories=("metal", "advanced"),
                       main_traits=[T("malleable", 3), T("void_ward", 1)]))
materials.append(gem("ender_crystal", "Ender Crystal", "Эндер-кристалл", "#FF1E5C6C", "gems/ender_crystal",
                     tier=TIER_IRON, level_hint="2", dur=450, speed=7.5, dmg=2.5, armor=16,
                     rarity=45, magic_armor=4,
                     main_traits=[T("lustrous", 2)], rod_traits=[T("brittle", 1)]))
materials.append(gem("vibrant_crystal", "Vibrant Crystal", "Яркий кристалл", "#FF3EC8B0", "gems/vibrant_crystal",
                     tier=TIER_IRON, level_hint="2", dur=500, speed=8.0, dmg=2.5, armor=16,
                     rarity=45, magic_armor=4,
                     main_traits=[T("synergistic", 2)]))
materials.append(gem("prescient_crystal", "Prescient Crystal", "Кристалл предвидения", "#FF8EA0BE",
                     "gems/prescient_crystal",
                     tier=TIER_IRON, level_hint="2", dur=450, speed=7.5, dmg=2.5, armor=16,
                     enchant=18, rarity=50,
                     main_traits=[T("fortunate", 2)], rod_traits=[T("brittle", 1)]))
materials.append(gem("enticing_crystal", "Enticing Crystal", "Кристалл приманки", "#FFB07EBE",
                     "gems/enticing_crystal",
                     tier=TIER_IRON, level_hint="2", dur=300, speed=6.5, dmg=1.5, armor=12,
                     rarity=30, enchant=10,
                     main_traits=[T("yummy", 1)]))
materials.append(gem("pulsating_crystal", "Pulsating Crystal", "Пульсирующий кристалл", "#FF7EC8DC",
                     "gems/pulsating_crystal",
                     tier=TIER_IRON, level_hint="2", dur=350, speed=7.0, dmg=2.0, armor=13,
                     rarity=35,
                     main_traits=[T("magnetic", 1)]))
materials.append(gem("weather_crystal", "Weather Crystal", "Кристалл погоды", "#FF9EC8E8",
                     "gems/weather_crystal",
                     tier=TIER_IRON, level_hint="2", dur=300, speed=6.5, dmg=1.5, armor=12,
                     rarity=30,
                     main_traits=[T("flexible", 1)]))
# --- Ender IO legacy alloys, removed upstream but kept here on optional_tag:
# they stay hidden while the tags are empty and activate if the mod ever brings them back.
materials.append(metal("copper_alloy", "Copper Alloy", "Медный сплав", "#FFB87333", "ingots/copper_alloy",
                       tier=TIER_IRON, level_hint="1", dur=280, speed=6.0, dmg=2.0, armor=14,
                       rarity=25, categories=("metal", "basic"),
                       main_traits=[T("malleable", 1)]))
materials.append(gem("crystalline_alloy", "Crystalline Alloy", "Кристаллический сплав", "#FFC0D8E8",
                     "ingots/crystalline_alloy",
                     tier=TIER_IRON, level_hint="2", dur=450, speed=7.0, dmg=2.5, armor=16,
                     rarity=45, magic_armor=5,
                     main_traits=[T("refractive", 1)]))
materials.append(gem("crystalline_pink_slime", "Crystalline Pink Slime", "Кристаллический розовый слим",
                     "#FFE8A0C8", "ingots/crystalline_pink_slime",
                     tier=TIER_IRON, level_hint="2", dur=400, speed=6.5, dmg=2.0, armor=14,
                     rarity=35,
                     main_traits=[T("organic", 1)]))
materials.append(metal("melodic_alloy", "Melodic Alloy", "Мелодический сплав", "#FF7E5CC0",
                       "ingots/melodic_alloy",
                       tier=TIER_DIAMOND, level_hint="3", dur=800, speed=8.5, dmg=4.0, armor=20,
                       toughness=2.5, rarity=60, categories=("metal", "advanced"),
                       main_traits=[T("synergistic", 2)]))
materials.append(metal("stellar_alloy", "Stellar Alloy", "Звёздный сплав", "#FFE8E0A0",
                       "ingots/stellar_alloy",
                       tier=TIER_NETHERITE, level_hint="4", dur=1400, speed=11.0, dmg=5.5, armor=24,
                       toughness=4, rarity=90, categories=("metal", "advanced"),
                       main_traits=[T("stellar", 2)]))

# --- The Undergarden woods (parent silentgear:wood, inherit base stats) ---
ug_woods = [
    ("smogstem", "Smogstem", "Смогостебель", "#FF8C9CB0"),
    ("wigglewood", "Wigglewood", "Изгибодревесник", "#FFDDBFC9"),
    ("grongle", "Grongle", "Гронгль", "#FF5E9B82"),
    ("ancient_root", "Ancient Root", "Древний корень", "#FF4F4438"),
]
for n, en, ru, col in ug_woods:
    materials.append(wood(n, en, ru, col, f"undergarden:{n}_planks"))

# --- Regions Unexplored woods ---
ru_woods = [
    ("alpha", "Alpha Wood", "Древесина альфы", "#FFB8714C"),
    ("baobab", "Baobab Wood", "Баобаб", "#FF9E8250"),
    ("blackwood", "Blackwood", "Чёрное дерево", "#FF3E3529"),
    ("brimwood", "Brimwood", "Серниевое дерево", "#FFD88434"),
    ("cobalt", "Cobalt Wood", "Кобальтовое дерево", "#FF3A5FA8"),
    ("cypress", "Cypress Wood", "Кипарис", "#FF5D7A54"),
    ("dead", "Dead Wood", "Мёртвое дерево", "#FF6E665C"),
    ("eucalyptus", "Eucalyptus Wood", "Эвкалипт", "#FFBFC6B2"),
    ("joshua", "Joshua Wood", "Древесина Джошуа", "#FFC2A468"),
    ("kapok", "Kapok Wood", "Капок", "#FFCE9F7C"),
    ("larch", "Larch Wood", "Лиственница", "#FF9C7444"),
    ("magnolia", "Magnolia Wood", "Магнолия", "#FFE3D8C8"),
    ("maple", "Maple Wood", "Клён", "#FFC85F3C"),
    ("palm", "Palm Wood", "Пальма", "#FFC9A46A"),
    ("pine", "Pine Wood", "Сосна", "#FF6E5636"),
    ("redwood", "Redwood", "Редвуд", "#FF8A4B32"),
    ("socotra", "Socotra Wood", "Сокотра", "#FFA05C48"),
    ("willow", "Willow Wood", "Ива", "#FF7C8F5C"),
    ("wisteria", "Wisteria Wood", "Глициния", "#FFB9A0D8"),
    ("pink_bioshroom", "Pink Bioshroom", "Розовый биогриб", "#FFDC8CB2"),
    ("yellow_bioshroom", "Yellow Bioshroom", "Жёлтый биогриб", "#FFE0C46A"),
    ("blue_bioshroom", "Blue Bioshroom", "Синий биогриб", "#FF6A8CC8"),
    ("green_bioshroom", "Green Bioshroom", "Зелёный биогриб", "#FF7CA86A"),
]
for n, en, ru, col in ru_woods:
    materials.append(wood(n, en, ru, col, f"regions_unexplored:{n}_planks"))

# ---------------------------------------------------------------------------
# Emit files
# ---------------------------------------------------------------------------
os.makedirs(DATA, exist_ok=True)
os.makedirs(ASSETS, exist_ok=True)
# stale per-wood tags from previous runs must not survive a regeneration
import shutil
tags_root = os.path.join(ROOT, "src", "main", "resources", "data", "sgpackmaterials", "tags")
if os.path.isdir(tags_root):
    shutil.rmtree(tags_root)
en_us = {}
ru_ru = {}


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


def emit_material(key, en, ru, color, doc, is_wood):
    display = {
        "color": color,
        "equippable": {
            "always_use_tint": True,
            "asset_id": "silentgear:generic_flat",
            "compound_asset_id": "silentgear:generic_flat",
            "equip_sound": "minecraft:item.armor.equip_generic",
        },
        "main_texture_type": "LOW_CONTRAST",
        "name": {"translate": f"material.sgpackmaterials.{key.replace('/', '.')}"},
        "name_prefix": "",
    }
    crafting = {
        "can_salvage": True,
        "categories": [] if is_wood else None,
        "gear_type_blacklist": [],
        "ingredient": None,
        "part_substitutes": {},
    }
    if is_wood:
        crafting["ingredient"] = doc["ingredient"]
        out = {"type": "silentgear:simple", "parent": "silentgear:wood",
               "crafting": crafting, "display": display, "properties": {}}
        # The per-wood item tag the ingredient references.
        tags_dir = os.path.join(ROOT, "src", "main", "resources", "data", "sgpackmaterials", "tags", "item", "wood")
        os.makedirs(tags_dir, exist_ok=True)
        write_json(os.path.join(tags_dir, f"{doc['name']}.json"),
                   {"replace": False, "values": doc["tag_values"]})
    else:
        crafting["ingredient"] = doc["ingredient"]
        crafting["categories"] = list(doc["categories"])
        display["main_texture_type"] = "HIGH_CONTRAST"
        display["equippable"]["asset_id"] = "silentgear:generic_shiny"
        display["equippable"]["compound_asset_id"] = "silentgear:generic_shiny"
        out = {"type": "silentgear:simple", "parent": "silentgear:empty",
               "crafting": crafting, "display": display, "properties": doc["props"]}
    write_json(os.path.join(DATA, f"{key}.json"), out)
    en_us[f"material.sgpackmaterials.{key}"] = en
    ru_ru[f"material.sgpackmaterials.{key}"] = ru


for m in materials:
    if m["kind"] == "wood":
        emit_material(f"wood/{m['name']}", m["en"], m["ru"], m["color"], m, True)
    else:
        emit_material(m["name"], m["en"], m["ru"], m["color"], m, False)

write_json(os.path.join(ASSETS, "en_us.json"), dict(sorted(en_us.items())))
write_json(os.path.join(ASSETS, "ru_ru.json"), dict(sorted(ru_ru.items())))
print(f"generated {len(materials)} materials, {len(en_us)} lang keys per locale")
