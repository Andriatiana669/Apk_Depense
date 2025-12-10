'use client';
import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import api from '@/lib/api';  // Fix: Import correct

export default function Home() {
  const router = useRouter();

  useEffect(() => {
    api.get('users/me/').then(res => {
      const poste = res.data.poste;
      if (poste === 'COMM') router.push('/commercial');
      else if (poste === 'CA') router.push('/ca');
      else if (poste === 'PROD') router.push('/prod');
      else router.push('/login');  // Fallback
    }).catch(() => router.push('/login'));
  }, [router]);

  return <div>Redirection...</div>;
}