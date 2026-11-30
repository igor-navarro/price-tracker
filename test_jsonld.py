from lojas.jsonld import _achar_produto, _para_float


def test_preco_formato_brasileiro():
    assert _para_float("1.299,90") == 1299.90


def test_preco_com_virgula():
    assert _para_float("139,99") == 139.99


def test_preco_com_ponto():
    assert _para_float("139.99") == 139.99


def test_preco_numerico():
    assert _para_float(150) == 150.0


def test_acha_produto_simples():
    dado = {"@type": "Product", "name": "Mouse"}
    assert _achar_produto(dado)["name"] == "Mouse"


def test_acha_produto_dentro_de_lista():
    dado = [{"@type": "BreadcrumbList"}, {"@type": "Product", "name": "SSD"}]
    assert _achar_produto(dado)["name"] == "SSD"


def test_acha_produto_dentro_de_graph():
    dado = {"@graph": [{"@type": "WebSite"}, {"@type": "Product", "name": "Fonte"}]}
    assert _achar_produto(dado)["name"] == "Fonte"


def test_acha_produto_com_tipo_em_lista():
    dado = {"@type": ["Product", "Thing"], "name": "Monitor"}
    assert _achar_produto(dado)["name"] == "Monitor"


def test_sem_produto_devolve_none():
    assert _achar_produto({"@type": "Organization"}) is None