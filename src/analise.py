"""Testa na parte guardada as hipóteses definidas na exploração.

Uso: uv run python src/analise.py

Cada diferença é estimada por bootstrap de filmes com reposição. O intervalo
de 95% é percentil; o p-valor unilateral é calculado sob a hipótese nula no
limiar mínimo relevante. A reamostragem da mesma unidade-filme preserva a
dependência entre grupos que podem compartilhar filmes.
"""

from __future__ import annotations

import math
import random
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parametros import DATA_CORTE  # noqa: E402

ROOT_DIR = Path(__file__).resolve().parent.parent
TRUSTED_PATH = ROOT_DIR / "data" / "trusted" / "filmes.parquet"
SEED = 20261210
N_BOOTSTRAP = 10_000
ALPHA = 0.05

# Limiares definidos com as diferenças observadas na exploração, sem consultar
# os resultados da parte guardada. São margens práticas, não estimativas.
# P1: 20 p.p. mantém uma diferença grande frente aos 26,3 p.p. exploratórios.
MINIMO_P1 = 0.20
# P2a: 12 p.p. é metade, arredondada, dos 23,6 p.p. entre Q4 e Q2.
MINIMO_P2A = 0.12
# P2b: 10 p.p. representa dez indicações adicionais por 100 filmes.
MINIMO_P2B = 0.10
# P3: 3 p.p. é metade, arredondada, da vantagem exploratória de 6,3 p.p.
MINIMO_P3 = 0.03

Statistic = Callable[[Sequence[int]], float | None]


def rate(
    indices: Sequence[int], group: Sequence[bool], outcome: Sequence[bool]
) -> float | None:
    denominator = sum(group[index] for index in indices)
    if denominator == 0:
        return None
    numerator = sum(group[index] and outcome[index] for index in indices)
    return numerator / denominator


def difference_of_rates(
    group_a: Sequence[bool],
    group_b: Sequence[bool],
    outcome: Sequence[bool],
) -> Statistic:
    def statistic(indices: Sequence[int]) -> float | None:
        rate_a = rate(indices, group_a, outcome)
        rate_b = rate(indices, group_b, outcome)
        if rate_a is None or rate_b is None:
            return None
        return rate_a - rate_b

    return statistic


def percentile(sorted_values: Sequence[float], probability: float) -> float:
    if not sorted_values:
        raise ValueError("A lista de valores para o percentil não pode estar vazia.")
    if not (0.0 <= probability <= 1.0):
        raise ValueError(
            f"A probabilidade deve estar entre 0 e 1, recebido: {probability}."
        )
    position = (len(sorted_values) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    fraction = position - lower
    return sorted_values[lower] * (1 - fraction) + sorted_values[upper] * fraction


def summarize_group(
    label: str, group: Sequence[bool], outcome: Sequence[bool]
) -> dict[str, Any]:
    denominator = sum(group)
    if denominator == 0:
        raise ValueError(f"O grupo '{label}' está vazio na parte guardada.")
    numerator = sum(
        is_member and has_outcome
        for is_member, has_outcome in zip(group, outcome)
    )
    taxa = numerator / denominator
    print(f"  {label}: {numerator}/{denominator} ({100 * taxa:.1f}%)")
    return {
        "grupo": label,
        "numerador": numerator,
        "denominador": denominator,
        "taxa": taxa,
    }


def run_test(
    label: str,
    statistic: Statistic,
    minimum_effect: float,
    reason: str,
    n_filmes: int,
    rng: random.Random,
) -> dict[str, Any]:
    observed = statistic(range(n_filmes))
    if observed is None or not math.isfinite(observed):
        raise ValueError(
            f"Não foi possível calcular a diferença observada para {label}."
        )

    samples: list[float] = []
    for _ in range(N_BOOTSTRAP):
        indices = [rng.randrange(n_filmes) for _ in range(n_filmes)]
        estimate = statistic(indices)
        if estimate is not None and math.isfinite(estimate):
            samples.append(estimate)

    if len(samples) < N_BOOTSTRAP * 0.95:
        raise RuntimeError(
            f"{label}: somente {len(samples)} de {N_BOOTSTRAP} "
            "reamostragens tinham todos os grupos representados."
        )

    samples.sort()
    ci_low = percentile(samples, ALPHA / 2)
    ci_high = percentile(samples, 1 - ALPHA / 2)

    # Centraliza a distribuição bootstrap no limite nulo e testa a cauda
    # superior: diferença maior que o mínimo definido antes da análise.
    centered_null = [sample - observed + minimum_effect for sample in samples]
    exceedances = sum(value >= observed for value in centered_null)
    p_value = (exceedances + 1) / (len(centered_null) + 1)

    if ci_low > minimum_effect:
        verdict = "confirmada"
    elif ci_high < minimum_effect:
        verdict = "não confirmada"
    else:
        verdict = "os dados não decidem"

    print(f"\n{label}")
    print(f"  Diferença observada: {100 * observed:+.1f} p.p.")
    print(f"  IC bootstrap de 95%: [{100 * ci_low:+.1f}, {100 * ci_high:+.1f}] p.p.")
    print(
        f"  p-valor unilateral (H0: diferença <= {100 * minimum_effect:.1f} p.p.): "
        f"{p_value:.4f}"
    )
    print(f"  Veredito pelo IC: {verdict}")
    print(f"  Margem mínima: {100 * minimum_effect:.1f} p.p. — {reason}")

    return {
        "hipotese": label,
        "limiar_minimo": minimum_effect,
        "diferenca_obs": observed,
        "ic_inferior": ci_low,
        "ic_superior": ci_high,
        "p_valor": p_value,
        "veredito": verdict,
        "n_reamostragens_validas": len(samples),
        "justificativa_limiar": reason,
    }


def assign_budget_quartiles(
    frame: pd.DataFrame, eligible: Sequence[bool]
) -> list[int | None]:
    quartiles: list[int | None] = [None] * len(frame)
    selected = frame.loc[list(eligible)].sort_values(
        ["orcamento", "tmdb_id"], kind="mergesort"
    )
    n = len(selected)
    if n < 4:
        raise ValueError("Menos de quatro filmes com orçamento para formar quartis.")

    quotient, remainder = divmod(n, 4)
    first_boundary = (quotient + 1) * remainder
    for position, row_index in enumerate(selected.index):
        if position < first_boundary:
            quartiles[row_index] = position // (quotient + 1) + 1
        else:
            quartiles[row_index] = (
                remainder + (position - first_boundary) // quotient + 1
            )
    return quartiles


def _to_strict_bool_list(series: pd.Series, column_name: str) -> list[bool]:
    if series.isna().any():
        raise ValueError(f"A coluna obrigatória '{column_name}' contém nulos.")
    return series.astype(bool).tolist()


def avaliar_guardada(
    heldout: pd.DataFrame,
    seed: int = SEED,
    verbose: bool = True,
) -> pd.DataFrame:
    """Executa os quatro testes bootstrap na parte guardada e retorna um DataFrame."""
    df = heldout.copy().reset_index(drop=True)
    if df.empty:
        raise ValueError(f"A parte guardada está vazia para o corte {DATA_CORTE}.")

    has_omdb = _to_strict_bool_list(df["tem_dado_omdb"], "tem_dado_omdb")
    outcomes = _to_strict_bool_list(df["teve_oscar_indicacao"], "teve_oscar_indicacao")
    franchise_raw = _to_strict_bool_list(df["tem_franquia"], "tem_franquia")

    n_filmes = len(df)
    n_omdb = sum(has_omdb)
    if n_omdb < n_filmes and verbose:
        print(
            f"Aviso: {n_filmes - n_omdb} filme(s) sem registro OMDB na parte guardada "
            "serão excluídos dos testes dependentes de OMDB."
        )

    rng = random.Random(seed)
    resultados: list[dict[str, Any]] = []

    genres = [
        {part.strip() for part in value.split(";") if part.strip()}
        if isinstance(value, str)
        else set()
        for value in df["generos"]
    ]
    drama = [has_omdb[i] and "Drama" in genres[i] for i in range(n_filmes)]
    comedy = [has_omdb[i] and "Comédia" in genres[i] for i in range(n_filmes)]
    if verbose:
        summarize_group("Drama", drama, outcomes)
        summarize_group("Comédia", comedy, outcomes)
    resultados.append(
        run_test(
            "P1 — indicação ao Oscar: Drama menos Comédia",
            difference_of_rates(drama, comedy, outcomes),
            MINIMO_P1,
            "20 p.p. preserva diferença substancial frente à separação observada na exploração.",
            n_filmes,
            rng,
        )
    )

    budget_eligible = [
        has_omdb[i] and pd.notna(df.at[i, "orcamento"]) for i in range(n_filmes)
    ]
    quartiles = assign_budget_quartiles(df, budget_eligible)
    q2 = [quartile == 2 for quartile in quartiles]
    q4 = [quartile == 4 for quartile in quartiles]
    if verbose:
        summarize_group("Orçamento Q2", q2, outcomes)
        summarize_group("Orçamento Q4", q4, outcomes)
    resultados.append(
        run_test(
            "P2a — indicação ao Oscar: orçamento Q4 menos Q2",
            difference_of_rates(q4, q2, outcomes),
            MINIMO_P2A,
            "12 p.p. é metade, arredondada, da diferença exploratória de 23,6 p.p.",
            n_filmes,
            rng,
        )
    )

    franchise = [has_omdb[i] and franchise_raw[i] for i in range(n_filmes)]
    not_franchise = [has_omdb[i] and not franchise_raw[i] for i in range(n_filmes)]
    if verbose:
        summarize_group("Franquia (com OMDB)", franchise, outcomes)
        summarize_group("Fora de franquia (com OMDB)", not_franchise, outcomes)
    resultados.append(
        run_test(
            "P2b — indicação ao Oscar: franquia menos fora de franquia (com OMDB)",
            difference_of_rates(franchise, not_franchise, outcomes),
            MINIMO_P2B,
            "10 p.p. equivale a dez indicações adicionais por 100 filmes e evita decidir por uma diferença trivial.",
            n_filmes,
            rng,
        )
    )

    metascore = df["metascore"]
    imdb = df["nota_imdb"]
    meta_low = [
        has_omdb[i] and pd.notna(metascore.iloc[i]) and metascore.iloc[i] < 40
        for i in range(n_filmes)
    ]
    meta_high = [
        has_omdb[i] and pd.notna(metascore.iloc[i]) and metascore.iloc[i] >= 80
        for i in range(n_filmes)
    ]
    imdb_low = [
        has_omdb[i] and pd.notna(imdb.iloc[i]) and imdb.iloc[i] < 6
        for i in range(n_filmes)
    ]
    imdb_high = [
        has_omdb[i] and pd.notna(imdb.iloc[i]) and imdb.iloc[i] >= 8
        for i in range(n_filmes)
    ]
    if verbose:
        summarize_group("Metascore < 40", meta_low, outcomes)
        summarize_group("Metascore >= 80", meta_high, outcomes)
        summarize_group("IMDb < 6", imdb_low, outcomes)
        summarize_group("IMDb >= 8", imdb_high, outcomes)

    def p3_statistic(indices: Sequence[int]) -> float | None:
        meta_gap_high = rate(indices, meta_high, outcomes)
        meta_gap_low = rate(indices, meta_low, outcomes)
        imdb_gap_high = rate(indices, imdb_high, outcomes)
        imdb_gap_low = rate(indices, imdb_low, outcomes)
        rates = (meta_gap_high, meta_gap_low, imdb_gap_high, imdb_gap_low)
        if any(value is None for value in rates):
            return None
        return (meta_gap_high - meta_gap_low) - (imdb_gap_high - imdb_gap_low)

    resultados.append(
        run_test(
            "P3 — vantagem do Metascore sobre o IMDb nas diferenças extremas",
            p3_statistic,
            MINIMO_P3,
            "3 p.p. é metade, arredondada, da vantagem exploratória de 6,3 p.p.",
            n_filmes,
            rng,
        )
    )

    return pd.DataFrame(resultados)


def main() -> None:
    if not TRUSTED_PATH.is_file():
        raise FileNotFoundError(
            f"Trusted não encontrada em {TRUSTED_PATH}. "
            "Execute uv run python src/transform.py antes da análise."
        )

    trusted = pd.read_parquet(TRUSTED_PATH)
    required = {
        "tmdb_id",
        "data_lancamento",
        "generos",
        "orcamento",
        "tem_franquia",
        "tem_dado_omdb",
        "teve_oscar_indicacao",
        "metascore",
        "nota_imdb",
    }
    missing = sorted(required - set(trusted.columns))
    if missing:
        raise ValueError(f"Colunas necessárias ausentes na trusted: {missing}")
    if trusted["tmdb_id"].duplicated().any():
        raise ValueError(
            "A trusted contém tmdb_id duplicado; a unidade deve ser um filme."
        )
    for column in ("tem_franquia", "tem_dado_omdb", "teve_oscar_indicacao"):
        if trusted[column].isna().any():
            raise ValueError(f"A coluna obrigatória {column} contém nulos.")

    dates = pd.to_datetime(trusted["data_lancamento"], errors="coerce")
    cutoff = pd.Timestamp(DATA_CORTE)
    heldout_mask = dates.notna() & dates.ge(cutoff)
    exploration_mask = dates.notna() & dates.lt(cutoff)
    heldout = trusted.loc[heldout_mask].copy().reset_index(drop=True)
    if heldout.empty:
        raise ValueError(f"A parte guardada está vazia para o corte {DATA_CORTE}.")
    if dates.loc[heldout_mask].lt(cutoff).any():
        raise AssertionError("A parte guardada contém filme anterior ao corte.")

    print(f"Corte temporal: {DATA_CORTE}")
    print(
        f"Trusted: {len(trusted)} filmes; exploração: {int(exploration_mask.sum())}; "
        f"parte guardada: {len(heldout)}."
    )
    print(
        f"Parte guardada com OMDB: {int(heldout['tem_dado_omdb'].sum())}/"
        f"{len(heldout)}."
    )
    print(f"Semente: {SEED}; reamostragens por teste: {N_BOOTSTRAP}.")
    print("Limiares definidos antes dos cálculos:")
    print(
        "  P1: 20 p.p. — diferença grande, pouco abaixo dos 26,3 p.p. "
        "da exploração."
    )
    print(
        "  P2a: 12 p.p. — metade arredondada da diferença exploratória "
        "de 23,6 p.p."
    )
    print("  P2b: 10 p.p. — dez indicações adicionais por 100 filmes.")
    print("  P3: 3 p.p. — metade arredondada da vantagem exploratória de 6,3 p.p.")

    avaliar_guardada(heldout, seed=SEED, verbose=True)


if __name__ == "__main__":
    main()
