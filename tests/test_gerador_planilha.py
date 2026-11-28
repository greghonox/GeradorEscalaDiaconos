"""Testes para a formatação da planilha Excel."""

from datetime import date

from openpyxl import load_workbook

from src.gerador_escala import DiaconoEscala
from src.gerador_planilha import GeradorPlanilha

DIACONOS = [("João", "19 99999-9999"), ("Maria", "19 99999-9998")]


def _escala():
    """Monta uma escala mínima com um evento em janeiro."""
    return [
        DiaconoEscala("João", "chave", "sabado", date(2027, 1, 2)),
        DiaconoEscala("Maria", "oferta", "sabado", date(2027, 1, 2)),
    ]


def test_cabecalho_linha3_preto_com_letras_brancas(tmp_path):
    """Todos os cabeçalhos da linha 3 devem ter fundo preto e letras brancas."""
    gerador = GeradorPlanilha(_escala(), 2027, DIACONOS, seed=1)
    arquivo = tmp_path / "escala.xlsx"
    gerador.gerar_planilha(str(arquivo))

    ws = gerador.wb["Janeiro a Março"]

    for col in range(1, 16):  # A:E, F:J e K:O
        celula = ws.cell(row=3, column=col)
        assert celula.fill.patternType == "solid"
        assert celula.fill.fgColor.rgb == "FF000000"
        assert celula.font.color.rgb == "FFFFFFFF"


def test_coluna_data_preta_em_todas_as_linhas_com_data(tmp_path):
    """A coluna DATA deve ser preta em cada linha que recebe uma data."""
    gerador = GeradorPlanilha(_escala(), 2027, DIACONOS, seed=1)
    gerador.gerar_planilha(str(tmp_path / "escala.xlsx"))

    ws = gerador.wb["Janeiro a Março"]

    assert ws["A4"].value == 2
    for row in range(4, 17):
        celula = ws.cell(row=row, column=1)
        if isinstance(celula.value, int):
            assert celula.fill.patternType == "solid"
            assert celula.fill.fgColor.rgb == "FF000000"
            assert celula.font.color.rgb == "FFFFFFFF"


def test_contatos_preto_com_letras_brancas(tmp_path):
    """Rótulos, nomes e telefones devem ter fundo preto e letras brancas."""
    gerador = GeradorPlanilha(_escala(), 2027, DIACONOS, seed=1)
    gerador.gerar_planilha(str(tmp_path / "escala.xlsx"))

    ws = gerador.wb["Janeiro a Março"]

    assert ws["G20"].value == "Nome"
    assert ws["I20"].value == "Telefone"
    assert ws["G21"].value == "João"
    assert ws["I21"].value == "19 99999-9999"

    for endereco in ("G20", "I20", "G21", "I21", "G22", "I22"):
        celula = ws[endereco]
        assert celula.fill.patternType == "solid"
        assert celula.fill.fgColor.rgb == "FF000000"
        assert celula.font.color.rgb == "FFFFFFFF"

    # As células ancoradas das regiões mescladas devem manter o estilo ao salvar
    arquivo = tmp_path / "escala.xlsx"
    ws_salvo = load_workbook(str(arquivo))["Janeiro a Março"]
    for endereco in ("G20", "I20", "G21", "I21"):
        assert ws_salvo[endereco].fill.fgColor.rgb == "FF000000"
        assert ws_salvo[endereco].font.color.rgb == "FFFFFFFF"
