"""Monta uma dashboard PBIR numa copia do PBIX original."""

import argparse
import json
import os
from pathlib import Path
import re
import uuid
import zipfile


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = PROJECT_ROOT / "power_bi_analise_de_dados.pbix"
DEFAULT_OUTPUT = PROJECT_ROOT / "power_bi_analise_de_dados_dashboard.pbix"
VISUAL_SCHEMA = (
    "https://developer.microsoft.com/json-schemas/fabric/item/report/"
    "definition/visualContainer/2.9.0/schema.json"
)

ACCENT = "#1769AA"
NAVY = "#16324F"
MUTED = "#5D728A"
WHITE = "#FFFFFF"


def literal(value: str) -> dict:
    return {"expr": {"Literal": {"Value": value}}}


def field_projection(
    column: str, *, aggregation: int | None = None, query_ref: str | None = None
) -> dict:
    source_column = {
        "Column": {
            "Expression": {"SourceRef": {"Entity": "Pedidos"}},
            "Property": column,
        }
    }
    if aggregation is None:
        field = source_column
        reference = f"Pedidos.{column}"
    else:
        field = {"Aggregation": {"Expression": source_column, "Function": aggregation}}
        aggregation_name = {
            0: "Sum",
            1: "Average",
            5: "CountNonNull",
        }[aggregation]
        reference = f"{aggregation_name}(Pedidos.{column})"
    return {
        "field": field,
        "queryRef": query_ref or reference,
        "nativeQueryRef": column,
        "active": True,
    }


def chart_title(text: str) -> list:
    return [
        {
            "properties": {
                "show": literal("true"),
                "text": literal("'" + text.replace("'", "''") + "'"),
                "fontSize": literal("14D"),
                "fontColor": {"solid": {"color": literal("'" + NAVY + "'")}},
            }
        }
    ]


def make_visual(
    visual_type: str,
    position: tuple[int, int, int, int],
    roles: dict[str, list[dict]] | None = None,
    *,
    title: str | None = None,
    textbox: str | None = None,
    text_size: int = 26,
    text_color: str = NAVY,
    text_weight: str = "bold",
) -> dict:
    x, y, width, height = position
    visual = {"visualType": visual_type}
    if roles:
        visual["query"] = {
            "queryState": {
                role: {"projections": projections}
                for role, projections in roles.items()
            }
        }
    if textbox is not None:
        paragraphs = json.dumps(
            [
                {
                    "textRuns": [
                        {
                            "value": textbox,
                            "textStyle": {
                                "fontSize": f"{text_size}pt",
                                "fontWeight": text_weight,
                                "color": text_color,
                            },
                        }
                    ]
                }
            ],
            ensure_ascii=False,
        )
        visual["objects"] = {
            "general": [{"properties": {"paragraphs": literal(paragraphs)}}]
        }
        visual["visualContainerObjects"] = {
            "background": [{"properties": {"show": literal("false")}}],
            "border": [{"properties": {"show": literal("false")}}],
            "title": [{"properties": {"show": literal("false")}}],
        }
    else:
        visual["drillFilterOtherVisuals"] = True
        if title:
            visual["visualContainerObjects"] = {"title": chart_title(title)}

    return {
        "$schema": VISUAL_SCHEMA,
        "name": uuid.uuid4().hex[:20],
        "position": {
            "x": x,
            "y": y,
            "z": 1000,
            "width": width,
            "height": height,
            "tabOrder": y * 10 + x,
        },
        "visual": visual,
    }


def build_dashboard_visuals() -> list[dict]:
    visuals = [
        make_visual(
            "textbox",
            (32, 16, 1200, 46),
            textbox="Analítica Logística",
            text_size=30,
        ),
        make_visual(
            "textbox",
            (34, 68, 1500, 26),
            textbox="Fluxo de pedidos, desempenho do armazém e procura",
            text_size=14,
            text_color=MUTED,
            text_weight="normal",
        ),
    ]

    slicers = [
        ("Região", "Regiao"),
        ("Produto", "Produto"),
        ("Prioridade", "Prioridade"),
    ]
    for index, (title, column) in enumerate(slicers):
        visuals.append(
            make_visual(
                "slicer",
                (32 + index * 620, 108, 600, 72),
                {"Values": [field_projection(column)]},
                title=title,
            )
        )

    metrics = [
        ("Total de pedidos", "ID_Pedido", 5),
        ("Unidades pedidas", "Quantidade", 0),
        ("Entrega média (h)", "Tempo_de_Entrega_h", 1),
        ("Pedidos perfeitos", "Pedido_Perfeito", 0),
        ("Custo médio/envio (MZN)", "Custo_Envio_MZN", 1),
    ]
    card_width = 352
    for index, (title, column, aggregation) in enumerate(metrics):
        visuals.append(
            make_visual(
                "cardVisual",
                (32 + index * 368, 194, card_width, 136),
                {"Data": [field_projection(column, aggregation=aggregation)]},
                title=title,
            )
        )

    visuals.extend(
        [
            make_visual(
                "lineChart",
                (32, 350, 944, 300),
                {
                    "Category": [field_projection("Data")],
                    "Y": [field_projection("Quantidade", aggregation=0)],
                },
                title="Procura ao longo do tempo",
            ),
            make_visual(
                "clusteredBarChart",
                (992, 350, 896, 300),
                {
                    "Category": [field_projection("Produto")],
                    "Y": [field_projection("Quantidade", aggregation=0)],
                },
                title="Unidades pedidas por produto",
            ),
            make_visual(
                "donutChart",
                (32, 674, 520, 350),
                {
                    "Category": [field_projection("Prioridade")],
                    "Y": [field_projection("ID_Pedido", aggregation=5)],
                },
                title="Pedidos por prioridade",
            ),
            make_visual(
                "tableEx",
                (568, 674, 1320, 350),
                {
                    "Values": [
                        field_projection(column)
                        for column in [
                            "Data",
                            "ID_Pedido",
                            "Produto",
                            "Regiao",
                            "Quantidade",
                            "Tempo_de_Entrega_h",
                            "Custo_Envio_MZN",
                        ]
                    ]
                },
                title="Detalhe dos pedidos",
            ),
        ]
    )
    return visuals


def apply_blue_theme(theme: dict) -> dict:
    theme["dataColors"] = [
        "#1769AA",
        "#2584C5",
        "#43A1D8",
        "#76BCE5",
        "#A9D6F2",
        "#124A78",
        "#4D779D",
        "#8AAFCB",
    ]
    theme.update(
        {
            "foreground": NAVY,
            "foregroundNeutralSecondary": MUTED,
            "foregroundNeutralTertiary": "#B3C2D0",
            "foregroundNeutralLight": "#7890A6",
            "background": "#F3F7FB",
            "backgroundLight": WHITE,
            "backgroundNeutral": "#E8F0F7",
            "backgroundDark": "#D6E4F0",
            "tableAccent": ACCENT,
            "shapeStroke": "#D6E4F0",
            "disabledText": "#91A3B4",
        }
    )
    theme["textClasses"].update(
        {
            "callout": {
                "fontSize": 24,
                "fontFace": "Segoe UI Semibold",
                "color": NAVY,
            },
            "title": {
                "fontSize": 14,
                "fontFace": "Segoe UI Semibold",
                "color": NAVY,
            },
            "header": {
                "fontSize": 12,
                "fontFace": "Segoe UI Semibold",
                "color": NAVY,
            },
            "label": {
                "fontSize": 10.5,
                "fontFace": "Segoe UI",
                "color": MUTED,
            },
        }
    )

    wildcard = theme["visualStyles"]["*"]["*"]
    wildcard["background"] = [
        {
            "show": True,
            "color": {"solid": {"color": WHITE}},
            "transparency": 0,
        }
    ]
    wildcard["border"] = [
        {
            "show": True,
            "width": 1,
            "radius": 10,
            "color": {"solid": {"color": "#D6E4F0"}},
        }
    ]
    wildcard["dropShadow"] = [
        {
            "show": True,
            "preset": "Custom",
            "angle": 90,
            "shadowDistance": 2,
            "shadowBlur": 8,
            "shadowSpread": 0,
            "transparency": 88,
        }
    ]

    page_style = theme["visualStyles"]["page"]["*"]
    page_style["background"] = [
        {"color": {"solid": {"color": "#F3F7FB"}}, "transparency": 0}
    ]
    page_style["outspace"] = [
        {"color": {"solid": {"color": "#E6EEF6"}}, "transparency": 0}
    ]
    return theme


def build_dashboard(source: Path, output: Path) -> int:
    source = source.resolve()
    output = output.resolve()
    if source == output:
        raise ValueError("O PBIX original nao pode ser sobrescrito.")
    if not source.is_file():
        raise FileNotFoundError(f"PBIX original nao encontrado: {source}")

    temporary_output = output.with_suffix(output.suffix + ".tmp")
    try:
        with zipfile.ZipFile(source, "r") as original:
            names = set(original.namelist())
            required = {
                "Report/definition/report.json",
                "Report/definition/pages/pages.json",
                "[Content_Types].xml",
                "Report/StaticResources/SharedResources/BaseThemes/Fluent2-CY26SU10.json",
            }
            missing = required.difference(names)
            if missing:
                raise ValueError(
                    "PBIX sem os ficheiros PBIR esperados: "
                    + ", ".join(sorted(missing))
                )

            pages_path = "Report/definition/pages/pages.json"
            pages = json.loads(original.read(pages_path).decode("utf-8-sig"))
            page_id = pages["activePageName"]
            page_path = f"Report/definition/pages/{page_id}/page.json"
            if page_path not in names:
                raise ValueError(f"Pagina ativa nao encontrada no PBIX: {page_path}")
            page = json.loads(original.read(page_path).decode("utf-8-sig"))
            theme_path = (
                "Report/StaticResources/SharedResources/"
                "BaseThemes/Fluent2-CY26SU10.json"
            )
            theme = json.loads(original.read(theme_path).decode("utf-8-sig"))

            page["displayName"] = "Dashboard Logística"
            theme = apply_blue_theme(theme)
            visuals = build_dashboard_visuals()

            replacements = {
                page_path: json.dumps(page, ensure_ascii=False, indent=2).encode("utf-8"),
                theme_path: json.dumps(theme, ensure_ascii=False, separators=(",", ":")).encode(
                    "utf-8"
                ),
            }
            content_types = original.read("[Content_Types].xml")
            content_types = re.sub(
                rb'<Override\s+PartName="/SecurityBindings"\s+ContentType="[^"]*"\s*/>',
                b"",
                content_types,
            )
            replacements["[Content_Types].xml"] = content_types

            output.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(temporary_output, "w") as rebuilt:
                for item in original.infolist():
                    if item.filename != "SecurityBindings" and item.filename not in replacements:
                        rebuilt.writestr(item, original.read(item.filename))
                for name, contents in replacements.items():
                    rebuilt.writestr(
                        name, contents, compress_type=zipfile.ZIP_DEFLATED
                    )
                for visual in visuals:
                    visual_path = (
                        f"Report/definition/pages/{page_id}/visuals/"
                        f"{visual['name']}/visual.json"
                    )
                    rebuilt.writestr(
                        visual_path,
                        json.dumps(
                            visual, ensure_ascii=False, indent=2
                        ).encode("utf-8"),
                        compress_type=zipfile.ZIP_DEFLATED,
                    )

        with zipfile.ZipFile(temporary_output, "r") as check:
            bad_member = check.testzip()
            if bad_member:
                raise zipfile.BadZipFile(
                    f"Arquivo corrompido durante a gravação: {bad_member}"
                )
            if "SecurityBindings" in check.namelist():
                raise zipfile.BadZipFile(
                    "A copia ainda contem SecurityBindings do PBIX original."
                )
        os.replace(temporary_output, output)
    finally:
        if temporary_output.exists():
            temporary_output.unlink()
    return len(visuals)


def main():
    parser = argparse.ArgumentParser(
        description="Cria uma dashboard azul e branca numa copia do PBIX."
    )
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    visual_count = build_dashboard(args.source, args.output)
    print(
        f"Dashboard criada com {visual_count} visuais: {args.output.resolve()}\n"
        "Abra a copia no Power BI Desktop para validar a apresentacao e atualizar "
        "a fonte de dados, se solicitado."
    )


if __name__ == "__main__":
    main()
