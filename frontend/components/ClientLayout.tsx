"use client";  // Au top absolu pour hooks (useState, useEffect)

import React, { useState, useEffect } from 'react';
import Link from "next/link";
import { usePathname } from 'next/navigation';  // ← Nouveau : pour détecter la route
import api from "@/lib/api";  // Ton instance Axios pour fetches

// Sidebar Component (copié et inchangé)
function Sidebar({ agencies }: { agencies: any[] }) {
  return (
    <nav className="flex-col sidebar d-flex position-relative">
      <div className="mb-4">
        <Link href="/" className="text-xl font-bold d-flex align-items-center text-decoration-none">
          <svg width="32" height="32" className="me-2" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2L2 7v7c0 5 10 8 10 8s10-3 10-8V7l-10-5z" />
          </svg>
          Agence Manager
        </Link>
      </div>

      <div>
        <Link href="/dashboard" className="w-full mb-3 btn btn-success">
          <i className="bi bi-speedometer2"></i> Tableau de bord
        </Link>
      </div>

      <div className="mt-3">
        <h6>Actions</h6>
        <div className="space-y-2">
          <Link href="/switch" className="w-full btn btn-outline btn-secondary"> <i className="bi bi-people"></i> Switch comptes</Link>
          <Link href="/agencies" className="w-full btn btn-outline btn-primary"> <i className="bi bi-building"></i> Agences</Link>
        </div>
      </div>

      <div className="absolute sidebar-footer bottom-4 left-4 right-4">
        <div className="mb-2 font-bold">Agences</div>
        <div className="overflow-auto agency-list max-h-56">
          {agencies?.length ? (
            <ul className="mb-0 space-y-1 list-none">
              {agencies.map(a => (
                <li key={a.id} className="flex items-center justify-between py-1">
                  <span>{a.name}</span>
                  <small className="text-base-content/60">{a.members_count || 0}</small>
                </li>
              ))}
            </ul>
          ) : (
            <small className="text-base-content/60">Aucune agence</small>
          )}
        </div>
      </div>
    </nav>
  );
}

// Header Component (copié et inchangé)
function Header({ user }: { user: any }) {
  return (
    <header className="mb-3 d-flex justify-content-end align-items-center">
      <div className="dropdown">
        <a href="#" className="d-flex align-items-center text-decoration-none dropdown-toggle" id="userMenu" data-bs-toggle="dropdown">
          {user?.photo ? (
            <img src={`${process.env.NEXT_PUBLIC_API_URL}${user.photo}`} className="profile-img me-2" alt="Photo" />
          ) : (
            <span className="profile-img d-inline-flex align-items-center justify-content-center bg-base-300 text-base-content me-2">
              <i className="bi bi-person"></i>
            </span>
          )}
          <strong>{user?.username || 'Invité'}</strong>
        </a>
        <ul className="dropdown-menu dropdown-menu-end">
          <li><Link href="/profil" className="dropdown-item"><i className="bi bi-person-circle me-2"></i> Profil</Link></li>
          <li><Link href="/modifier-profil" className="dropdown-item"><i className="bi bi-pencil-square me-2"></i> Modifier profil</Link></li>
          <li><hr className="dropdown-divider" /></li>
          <li><Link href="/logout" className="dropdown-item"><i className="bi bi-box-arrow-right me-2"></i> Déconnexion</Link></li>
        </ul>
      </div>
    </header>
  );
}

// Composant principal (avec condition pour Sidebar/Header)
export default function ClientLayout({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState(null);
  const [agencies, setAgencies] = useState([]);
  const pathname = usePathname();  // ← Récupère la route actuelle

  // Routes d'auth où on cache Sidebar/Header
  const isAuthPage = pathname.startsWith('/login') || pathname.startsWith('/register');

  useEffect(() => {
    if (isAuthPage) return;  // Pas de fetch sur pages auth (pas besoin)

    // Fetch current user
    api.get('users/me/')
      .then(res => setUser(res.data))
      .catch(() => {
        const storedUser = localStorage.getItem('user');
        if (storedUser) setUser(JSON.parse(storedUser));
      });

    // Fetch agencies
    api.get('agencies/')
      .then(res => setAgencies(res.data))
      .catch(() => {});
  }, [isAuthPage]);  // Re-fetch si route change

  if (isAuthPage) {
    // Sur /login ou /register : Juste les enfants (form centré, sans sidebar/header)
    return <main className="content">{children}</main>;  // Utilise .content pour padding
  }

  // Sur autres pages : Sidebar + Header + enfants
  return (
    <div className="flex min-h-screen">
      <Sidebar agencies={agencies} />
      <div className="flex-1 p-5 ml-0 md:ml-64">
        <Header user={user} />
        <main>{children}</main>
      </div>
    </div>
  );
}