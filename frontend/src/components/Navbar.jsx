import { useState } from 'react'
import { Link, NavLink } from '../router/Router'
import { useAuth } from '../auth/authContext'

export default function Navbar() {
  const { user, logout } = useAuth()
  const [aberto, setAberto] = useState(false)

  function fecharMenu() {
    setAberto(false)
  }

  function sair() {
    fecharMenu()
    logout()
  }

  return (
    <nav className="navbar navbar-expand-lg navbar-dark app-navbar sticky-top">
      <div className="container">
        <Link
          className="navbar-brand brand"
          to="/"
          onClick={fecharMenu}
        >
          MeuCheckin
        </Link>

        <button
          className="navbar-toggler"
          type="button"
          aria-controls="menu-principal"
          aria-expanded={aberto}
          aria-label="Alternar menu"
          onClick={() => setAberto((v) => !v)}
        >
          <span className="navbar-toggler-icon" />
        </button>

        <div
          className={`collapse navbar-collapse ${aberto ? 'show' : ''}`}
          id="menu-principal"
        >
          <ul className="navbar-nav me-auto">
            <li className="nav-item">
              <NavLink
                className="nav-link"
                to="/"
                end
                onClick={fecharMenu}
              >
                Buscar hotéis
              </NavLink>
            </li>

            {user && !user.is_admin && (
              <li className="nav-item">
                <NavLink
                  className="nav-link"
                  to="/minhas-reservas"
                  onClick={fecharMenu}
                >
                  Minhas reservas
                </NavLink>
              </li>
            )}

            {user?.is_admin && (
              <li className="nav-item">
                <NavLink
                  className="nav-link"
                  to="/admin"
                  onClick={fecharMenu}
                >
                  Painel administrativo
                </NavLink>
              </li>
            )}
          </ul>

          <div className="d-flex align-items-center gap-2 pt-2 pt-lg-0">
            {user ? (
              <>
                <span className="text-white-50 small me-1">
                  {user.nome}
                  {user.is_admin && (
                    <span className="badge text-bg-light ms-2">admin</span>
                  )}
                </span>

                <button
                  type="button"
                  className="btn btn-outline-light btn-sm"
                  onClick={sair}
                >
                  Sair
                </button>
              </>
            ) : (
              <>
                <Link
                  className="btn btn-outline-light btn-sm"
                  to="/login"
                  onClick={fecharMenu}
                >
                  Entrar
                </Link>

                <Link
                  className="btn btn-light btn-sm"
                  to="/login?modo=cadastro"
                  onClick={fecharMenu}
                >
                  Cadastrar-se
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  )
}
