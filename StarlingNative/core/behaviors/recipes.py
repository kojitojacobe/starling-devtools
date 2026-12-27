"""Validação e geração de receitas de crafting do StarlingNative."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic, expect_keys, parse_toml

ID_RE = re.compile(r"^[a-z0-9_]{1,64}$")
ITEM_RE = re.compile(r"^#?[a-z0-9_.-]+:[a-z0-9_./-]+$")
COOKING_TYPES = {"smelting", "blasting", "smoking", "campfire"}
CRAFTING_CATEGORIES = {"building", "redstone", "equipment", "misc"}


def compile_recipe(
    path: str,
    data: bytes,
    namespace: str,
    out: dict[str, bytes],
    errors: list[Diagnostic],
) -> tuple[str, str, list[str]] | None:
    recipe = parse_toml(data, path, errors)
    expect_keys(recipe, {
        "id", "type", "pattern", "ingredients", "result", "count", "category",
        "experience", "cooking_time", "template", "base", "addition",
    }, path, errors)

    recipe_id = recipe.get("id", Path(path).stem.lower())
    valid = True
    if not isinstance(recipe_id, str) or not ID_RE.fullmatch(recipe_id):
        errors.append(diagnostic(path, "id deve conter letras minúsculas, números ou underscore (até 64 caracteres)"))
        valid = False
        recipe_id = Path(path).stem.lower()

    recipe_type = recipe.get("type")
    allowed_types = {"shaped", "shapeless", "smithing", "stonecutting", *COOKING_TYPES}
    if not isinstance(recipe_type, str) or recipe_type not in allowed_types:
        errors.append(diagnostic(path, "type obrigatório; use shaped, shapeless, smithing, stonecutting, smelting, blasting, smoking ou campfire"))
        valid = False

    result = recipe.get("result")
    if not isinstance(result, str) or not re.fullmatch(r"[a-z0-9_.-]+:[a-z0-9_./-]+", result):
        errors.append(diagnostic(path, "result obrigatório; use um id completo, como 'meu_addon:minha_espada'"))
        valid = False
        result = "minecraft:air"
    elif result == "minecraft:air":
        errors.append(diagnostic(path, "result não pode ser minecraft:air"))
        valid = False

    count = recipe.get("count", 1)
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= 64:
        errors.append(diagnostic(path, "count deve ser um inteiro entre 1 e 64"))
        valid = False
        count = 1

    generated: dict[str, Any] = {
        "type": f"minecraft:crafting_{recipe_type}" if recipe_type in {"shaped", "shapeless"} else ("minecraft:smithing_transform" if recipe_type == "smithing" else ("minecraft:campfire_cooking" if recipe_type == "campfire" else f"minecraft:{recipe_type}")),
    }
    category = recipe.get("category")
    if category is not None:
        allowed_categories = CRAFTING_CATEGORIES if recipe_type in {"shaped", "shapeless"} else ({"food", "blocks", "misc"} if recipe_type in COOKING_TYPES else set())
        if not isinstance(category, str) or category not in allowed_categories:
            errors.append(diagnostic(path, f"category inválida; opções: {', '.join(sorted(allowed_categories))}"))
            valid = False
        else:
            generated["category"] = category
    ingredient_ids: list[str] = []
    if recipe_type == "shaped":
        pattern = recipe.get("pattern")
        keys = recipe.get("ingredients")
        if not isinstance(pattern, list) or not 1 <= len(pattern) <= 3 or not all(isinstance(row, str) and 1 <= len(row) <= 3 for row in pattern):
            errors.append(diagnostic(path, "pattern deve ter de 1 a 3 linhas, cada uma com 1 a 3 caracteres"))
            valid = False
            pattern = []
        elif len({len(row) for row in pattern}) != 1:
            errors.append(diagnostic(path, "todas as linhas de pattern precisam ter a mesma largura"))
            valid = False

        if not isinstance(keys, dict) or not keys:
            errors.append(diagnostic(path, "receita shaped precisa de [ingredients] com símbolos e ids de item"))
            valid = False
            keys = {}
        used_symbols = {symbol for row in pattern for symbol in row if symbol != " "}
        for symbol, item_id in keys.items():
            if not isinstance(symbol, str) or len(symbol) != 1 or symbol == " " or not symbol.isprintable():
                errors.append(diagnostic(path, "cada chave de [ingredients] deve ser um único caractere diferente de espaço"))
                valid = False
            if not isinstance(item_id, str) or not ITEM_RE.fullmatch(item_id):
                errors.append(diagnostic(path, f"ingrediente '{symbol}' deve ser um id completo, como 'minecraft:emerald'"))
                valid = False
            else:
                ingredient_ids.append(item_id)
        missing = used_symbols - set(keys)
        unused = set(keys) - used_symbols
        if missing:
            errors.append(diagnostic(path, f"pattern usa símbolos sem ingrediente: {', '.join(sorted(missing))}"))
            valid = False
        if unused:
            errors.append(diagnostic(path, f"[ingredients] declara símbolos não usados em pattern: {', '.join(sorted(unused))}"))
            valid = False
        generated["pattern"] = pattern
        generated["key"] = keys
    elif recipe_type == "shapeless":
        if "pattern" in recipe:
            errors.append(diagnostic(path, "pattern só pode ser usado em receitas shaped"))
            valid = False
        ingredients = recipe.get("ingredients")
        if not isinstance(ingredients, list) or not 1 <= len(ingredients) <= 9:
            errors.append(diagnostic(path, "receita shapeless precisa de 1 a 9 ids em ingredients = [...]"))
            valid = False
            ingredients = []
        for index, item_id in enumerate(ingredients):
            if not isinstance(item_id, str) or not ITEM_RE.fullmatch(item_id):
                errors.append(diagnostic(path, f"ingredients[{index}] deve ser um id completo, como 'minecraft:emerald'"))
                valid = False
            else:
                ingredient_ids.append(item_id)
        generated["ingredients"] = ingredients
    elif recipe_type in COOKING_TYPES:
        if "pattern" in recipe:
            errors.append(diagnostic(path, "pattern não se aplica a receitas de forno"))
            valid = False
        ingredient = recipe.get("ingredients")
        if isinstance(ingredient, list) and len(ingredient) == 1:
            ingredient = ingredient[0]
        if not isinstance(ingredient, str) or not ITEM_RE.fullmatch(ingredient):
            errors.append(diagnostic(path, "receita de forno exige ingredients = \"namespace:item\" ou \"#namespace:tag\""))
            valid = False
        else:
            ingredient_ids.append(ingredient)
            generated["ingredient"] = ingredient
        cooking_time = recipe.get("cooking_time", 200)
        if isinstance(cooking_time, bool) or not isinstance(cooking_time, int) or not 1 <= cooking_time <= 2_147_483_647:
            errors.append(diagnostic(path, "cooking_time deve ser um inteiro positivo"))
            valid = False
            cooking_time = 200
        experience = recipe.get("experience", 0.0)
        if isinstance(experience, bool) or not isinstance(experience, (int, float)) or not math.isfinite(experience) or experience < 0:
            errors.append(diagnostic(path, "experience deve ser um número finito não negativo"))
            valid = False
            experience = 0.0
        generated["cookingtime"] = cooking_time
        generated["experience"] = float(experience)
    elif recipe_type == "stonecutting":
        ingredient = recipe.get("ingredients")
        if set(recipe) - {"id", "type", "ingredients", "result", "count"}:
            errors.append(diagnostic(path, "receita do cortador de pedra só usa ingredients, result e count"))
            valid = False
        if not isinstance(ingredient, str) or not ITEM_RE.fullmatch(ingredient):
            errors.append(diagnostic(path, "receita do cortador de pedra exige ingredients = \"namespace:item\" ou \"#namespace:tag\""))
            valid = False
        else:
            ingredient_ids.append(ingredient)
            generated["ingredient"] = ingredient
    elif recipe_type == "smithing":
        if "pattern" in recipe or "ingredients" in recipe:
            errors.append(diagnostic(path, "pattern e ingredients não se aplicam a receitas de ferraria; use template, base e addition"))
            valid = False
        for field in ("template", "base", "addition"):
            ingredient = recipe.get(field)
            if not isinstance(ingredient, str) or not ITEM_RE.fullmatch(ingredient):
                errors.append(diagnostic(path, f"{field} obrigatório; use um id de item ou tag completo"))
                valid = False
            else:
                generated[field] = ingredient
    else:
        valid = False

    used = [*ingredient_ids, *(generated.get(field) for field in ("template", "base", "addition"))]
    for tag in dict.fromkeys(i for i in used if isinstance(i, str) and i.startswith("#forge:")):
        errors.append(diagnostic(path, f"a tag {tag} não existe no Starling; as tags comuns usam c:, ex.: #c:slime_balls"))
        valid = False
    if valid:
        generated["result"] = {"id": result, "count": count}
        output = f"data/{namespace}/recipe/{recipe_id}.json"
        out[output] = (json.dumps(generated, indent=2, ensure_ascii=False) + "\n").encode()
        unlock = {
            "parent": "minecraft:recipes/root",
            "criteria": {
                f"has_ingredient_{index}": {
                    "trigger": "minecraft:inventory_changed",
                    "conditions": {"items": [{"items": item_id}]},
                }
                for index, item_id in enumerate(dict.fromkeys(ingredient_ids))
            },
            "rewards": {"recipes": [f"{namespace}:{recipe_id}"]},
        }
        unlock_output = f"data/{namespace}/advancement/recipes/{recipe_id}.json"
        out[unlock_output] = (json.dumps(unlock, indent=2, ensure_ascii=False) + "\n").encode()
        return recipe_id, result, ingredient_ids
    return None
