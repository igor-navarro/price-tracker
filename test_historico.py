import historico


def _usar_banco_temporario(tmp_path, monkeypatch):
    monkeypatch.setattr(historico, "DB", str(tmp_path / "teste.db"))


def test_salvar_e_listar(tmp_path, monkeypatch):
    _usar_banco_temporario(tmp_path, monkeypatch)
    historico.salvar("Mouse", "Kabum", 139.99, "https://exemplo.com/a")
    historico.salvar("Mouse", "Terabyte", 149.90, "https://exemplo.com/b")

    linhas = historico.listar("Mouse")

    assert len(linhas) == 2
    assert {linha[1] for linha in linhas} == {"Kabum", "Terabyte"}


def test_listar_produto_sem_registro(tmp_path, monkeypatch):
    _usar_banco_temporario(tmp_path, monkeypatch)
    assert historico.listar("Nada") == []


def test_produtos_ficam_separados(tmp_path, monkeypatch):
    _usar_banco_temporario(tmp_path, monkeypatch)
    historico.salvar("Mouse", "Kabum", 139.99, "https://exemplo.com/a")
    historico.salvar("Fonte", "Kabum", 269.99, "https://exemplo.com/c")

    assert len(historico.listar("Mouse")) == 1
    assert len(historico.listar("Fonte")) == 1


def test_preco_guardado_corretamente(tmp_path, monkeypatch):
    _usar_banco_temporario(tmp_path, monkeypatch)
    historico.salvar("Mouse", "Kabum", 139.99, "https://exemplo.com/a")

    _, loja, preco = historico.listar("Mouse")[0]

    assert loja == "Kabum"
    assert preco == 139.99