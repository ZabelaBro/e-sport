class ErroNegocio(Exception):
    """Exceção base para todas as regras de negócio do domínio."""


class NaoEncontradoError(ErroNegocio):
    """Recurso solicitado não encontrado (mapeado para HTTP 404)."""


class ConflitoError(ErroNegocio):
    """Conflito de estado ou duplicidade de recurso (mapeado para HTTP 409)."""


class DadoInvalidoError(ErroNegocio):
    """Dados ou operação inválidos segundo as regras de negócio (mapeado para HTTP 422)."""
