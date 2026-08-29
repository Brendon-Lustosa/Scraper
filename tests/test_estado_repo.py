from src.repositories.estado_repo import EstadoRepo


def test_ler_sem_estado_retorna_none(tmp_path):
    repo = EstadoRepo(tmp_path / "estado.json")
    assert repo.ler() is None
