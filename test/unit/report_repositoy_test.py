
# test/unit/report_repositoy_test.py

import pytest
from unittest.mock import MagicMock

import infrastructure.db.repositories as repo_module
from infrastructure.db.repositories import ReportRepository


# ---------- Fixture: dummies de dominio y modelos, parcheados en el módulo ----------

@pytest.fixture(autouse=True)
def patch_domain_and_models(monkeypatch):
    """
    Sustituimos Report, ReportModel, ReportTargetType, ReportStatus
    y select() por versiones simplificadas para no depender de SQLAlchemy
    ni de tus clases reales de dominio.
    """

    class DummyReport:
        def __init__(
            self,
            id,
            reporter_id,
            target_type,
            ride_id,
            reported_user_id,
            reason,
            description,
            status,
            created_at,
            updated_at,
        ):
            self.id = id
            self.reporter_id = reporter_id
            self.target_type = target_type
            self.ride_id = ride_id
            self.reported_user_id = reported_user_id
            self.reason = reason
            self.description = description
            self.status = status
            self.created_at = created_at
            self.updated_at = updated_at

    class DummyReportModel:
        # Atributos de clase para simular columnas de SQLAlchemy
        id = "id_column"
        reporter_id = "reporter_id_column"
        target_type = "target_type_column"
        ride_id = "ride_id_column"
        reported_user_id = "reported_user_id_column"
        reason = "reason_column"
        description = "description_column"
        status = "status_column"
        created_at = "created_at_column"
        updated_at = "updated_at_column"

        def __init__(
            self,
            id,
            reporter_id,
            target_type,
            ride_id,
            reported_user_id,
            reason,
            description,
            status,
            created_at,
            updated_at,
        ):
            # atributos de instancia, los valores reales
            self.id = id
            self.reporter_id = reporter_id
            self.target_type = target_type
            self.ride_id = ride_id
            self.reported_user_id = reported_user_id
            self.reason = reason
            self.description = description
            self.status = status
            self.created_at = created_at
            self.updated_at = updated_at

    class DummyReportTargetType:
        RIDE = "RIDE"
        USER = "USER"

    class DummyReportStatus:
        PENDING = "PENDING"
        RESOLVED = "RESOLVED"

    # Parcheamos en el módulo real
    monkeypatch.setattr(repo_module, "Report", DummyReport, raising=False)
    monkeypatch.setattr(repo_module, "ReportModel", DummyReportModel, raising=False)
    monkeypatch.setattr(
        repo_module, "ReportTargetType", DummyReportTargetType, raising=False
    )
    monkeypatch.setattr(
        repo_module, "ReportStatus", DummyReportStatus, raising=False
    )

    # ---- Parche IMPORTANTÍSIMO: sustituir select() de SQLAlchemy por uno dummy ----
    class DummySelect:
        def __init__(self, model):
            self.model = model
            self._where_clause = None

        def where(self, *args, **kwargs):
            self._where_clause = (args, kwargs)
            return self

    def fake_select(model):
        return DummySelect(model)

    monkeypatch.setattr(repo_module, "select", fake_select, raising=False)

    yield


# ---------- Helper para simular resultados de session.execute(...) ----------

class DummyExecuteResult:
    """
    Simula el resultado de db.execute(stmt) para:
      - scalar_one_or_none()
      - scalars().all()
    """

    class _Scalars:
        def __init__(self, values):
            self._values = values

        def all(self):
            return list(self._values)

    def __init__(self, scalar=None, scalars_list=None):
        self._scalar = scalar
        self._scalars_list = scalars_list or []

    def scalar_one_or_none(self):
        return self._scalar

    def scalars(self):
        return DummyExecuteResult._Scalars(self._scalars_list)


# ---------- Tests de _to_entity ----------

def test__to_entity_maps_all_fields():
    model = repo_module.ReportModel(
        id="rep-1",
        reporter_id="user-1",
        target_type=repo_module.ReportTargetType.RIDE,
        ride_id=123,
        reported_user_id="user-2",
        reason="dangerous driving",
        description="Some description",
        status=repo_module.ReportStatus.PENDING,
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z",
    )

    entity = repo_module._to_entity(model)

    assert isinstance(entity, repo_module.Report)
    assert entity.id == "rep-1"
    assert entity.reporter_id == "user-1"
    assert entity.target_type == repo_module.ReportTargetType.RIDE
    assert entity.ride_id == 123
    assert entity.reported_user_id == "user-2"
    assert entity.reason == "dangerous driving"
    assert entity.description == "Some description"
    assert entity.status == repo_module.ReportStatus.PENDING
    assert entity.created_at == "2024-01-01T00:00:00Z"
    assert entity.updated_at == "2024-01-01T00:00:00Z"


# ---------- Tests de create ----------

def test_create_persists_and_returns_report():
    db = MagicMock()
    repo = ReportRepository(db)

    report = repo_module.Report(
        id="rep-1",
        reporter_id="user-1",
        target_type=repo_module.ReportTargetType.RIDE,
        ride_id=123,
        reported_user_id="user-2",
        reason="dangerous driving",
        description="desc",
        status=repo_module.ReportStatus.PENDING,
        created_at="created",
        updated_at="updated",
    )

    # Para que refresh no haga nada especial
    db.refresh.side_effect = lambda model: None

    result = repo.create(report)

    # Se ha creado un ReportModel y añadido a la sesión
    db.add.assert_called_once()
    model_added = db.add.call_args.args[0]
    assert isinstance(model_added, repo_module.ReportModel)
    assert model_added.id == "rep-1"
    assert model_added.reporter_id == "user-1"
    assert model_added.target_type == repo_module.ReportTargetType.RIDE
    assert model_added.ride_id == 123
    assert model_added.reported_user_id == "user-2"
    assert model_added.reason == "dangerous driving"
    assert model_added.description == "desc"
    assert model_added.status == repo_module.ReportStatus.PENDING

    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(model_added)

    # El resultado es la entidad mapeada
    assert isinstance(result, repo_module.Report)
    assert result.id == "rep-1"


# ---------- Tests de get_by_id ----------

def test_get_by_id_returns_report_when_found():
    db = MagicMock()
    repo = ReportRepository(db)

    model = repo_module.ReportModel(
        id="rep-1",
        reporter_id="user-1",
        target_type=repo_module.ReportTargetType.USER,
        ride_id=None,
        reported_user_id="user-2",
        reason="spam",
        description="desc",
        status=repo_module.ReportStatus.PENDING,
        created_at="c",
        updated_at="u",
    )
    db.execute.return_value = DummyExecuteResult(scalar=model)

    result = repo.get_by_id("rep-1")

    db.execute.assert_called_once()
    assert isinstance(result, repo_module.Report)
    assert result.id == "rep-1"
    assert result.reported_user_id == "user-2"


def test_get_by_id_returns_none_when_not_found():
    db = MagicMock()
    repo = ReportRepository(db)

    db.execute.return_value = DummyExecuteResult(scalar=None)

    result = repo.get_by_id("rep-404")

    assert result is None


# ---------- Tests de list_by_ride ----------

def test_list_by_ride_returns_reports():
    db = MagicMock()
    repo = ReportRepository(db)

    model1 = repo_module.ReportModel(
        id="rep-1",
        reporter_id="user-1",
        target_type=repo_module.ReportTargetType.RIDE,
        ride_id=10,
        reported_user_id="user-2",
        reason="dangerous driving",
        description="desc1",
        status=repo_module.ReportStatus.PENDING,
        created_at="c1",
        updated_at="u1",
    )
    model2 = repo_module.ReportModel(
        id="rep-2",
        reporter_id="user-3",
        target_type=repo_module.ReportTargetType.RIDE,
        ride_id=10,
        reported_user_id="user-4",
        reason="late pickup",
        description="desc2",
        status=repo_module.ReportStatus.RESOLVED,
        created_at="c2",
        updated_at="u2",
    )

    db.execute.return_value = DummyExecuteResult(scalars_list=[model1, model2])

    results = list(repo.list_by_ride(ride_id=10))

    db.execute.assert_called_once()
    assert len(results) == 2
    assert {r.id for r in results} == {"rep-1", "rep-2"}
    assert all(isinstance(r, repo_module.Report) for r in results)


# ---------- Tests de list_by_user ----------

def test_list_by_user_returns_reports():
    db = MagicMock()
    repo = ReportRepository(db)

    model1 = repo_module.ReportModel(
        id="rep-1",
        reporter_id="user-1",
        target_type=repo_module.ReportTargetType.USER,
        ride_id=None,
        reported_user_id="target",
        reason="abuse",
        description="desc1",
        status=repo_module.ReportStatus.PENDING,
        created_at="c1",
        updated_at="u1",
    )
    model2 = repo_module.ReportModel(
        id="rep-2",
        reporter_id="user-2",
        target_type=repo_module.ReportTargetType.USER,
        ride_id=None,
        reported_user_id="target",
        reason="spam",
        description="desc2",
        status=repo_module.ReportStatus.RESOLVED,
        created_at="c2",
        updated_at="u2",
    )

    db.execute.return_value = DummyExecuteResult(scalars_list=[model1, model2])

    results = list(repo.list_by_user(user_id="target"))

    db.execute.assert_called_once()
    assert len(results) == 2
    assert all(r.reported_user_id == "target" for r in results)


# ---------- Tests de change_status ----------

def test_change_status_updates_model_and_returns_report():
    db = MagicMock()
    repo = ReportRepository(db)

    # Modelo existente
    model = repo_module.ReportModel(
        id="rep-1",
        reporter_id="user-1",
        target_type=repo_module.ReportTargetType.USER,
        ride_id=None,
        reported_user_id="user-2",
        reason="abuse",
        description="desc",
        status=repo_module.ReportStatus.PENDING,
        created_at="c",
        updated_at="old",
    )
    db.execute.return_value = DummyExecuteResult(scalar=model)

    result = repo.change_status("rep-1", repo_module.ReportStatus.RESOLVED)

    db.execute.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(model)

    assert model.status == repo_module.ReportStatus.RESOLVED
    # No sabemos el valor exacto de updated_at (usa datetime.utcnow()),
    # pero sí que debería haber cambiado respecto al valor inicial.
    assert model.updated_at != "old"

    assert isinstance(result, repo_module.Report)
    assert result.id == "rep-1"
    assert result.status == repo_module.ReportStatus.RESOLVED


def test_change_status_returns_none_when_not_found():
    db = MagicMock()
    repo = ReportRepository(db)

    db.execute.return_value = DummyExecuteResult(scalar=None)

    result = repo.change_status("rep-404", repo_module.ReportStatus.RESOLVED)

    assert result is None
    db.commit.assert_not_called()
    db.refresh.assert_not_called()

