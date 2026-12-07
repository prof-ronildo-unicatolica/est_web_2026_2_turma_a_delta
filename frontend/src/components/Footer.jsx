
import { healthApi } from '../api/services'
import useFetch from '../hooks/useFetch'

const ANO_ATUAL = new Date().getFullYear()

function classeStatusApi(loading, online) {
  if (loading) return 'dot-wait'
  if (online) return 'dot-ok'
  return 'dot-off'
}

function mensagemStatusApi(loading, online) {
  if (loading) return 'verificando API'
  if (online) return 'API online'
  return 'API indisponível'
}

export default function Footer() {
  const { data, loading, error } = useFetch(() => healthApi.check(), [])
  const online = !loading && !error && data
  const estado = mensagemStatusApi(loading, online)

  return (
    <footer className="app-footer py-4 mt-5">
      <div className="container d-flex flex-wrap justify-content-between gap-2 small text-secondary">
        <span>&copy; {ANO_ATUAL} MeuCheckin</span>
        <span className="d-inline-flex align-items-center gap-2" role="status">
          <span
            className={`dot ${classeStatusApi(loading, online)}`}
            aria-hidden="true"
          />
          {estado}
        </span>
      </div>
    </footer>
  )
}
