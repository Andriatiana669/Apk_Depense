'use client';
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { authAPI, agenciesAPI, prestationTypesAPI } from '@/lib/api';

export default function RegisterPage() {
  const [formData, setFormData] = useState({
    username: '',
    first_name: '',
    last_name: '',
    email: '',
    poste: 'COMM',  // Default
    agence_id: '',
    prestation_type_ids: [] as number[],
    password: '',
  });
  const [agences, setAgences] = useState<any[]>([]);  // Fix: Type as any[]
  const [prestationTypes, setPrestationTypes] = useState<any[]>([]);  // Fix: Type as any[]
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  // Fetch agences et prestation types au montage
  useEffect(() => {
    agenciesAPI.getAgencies().then(setAgences).catch(console.error);
    prestationTypesAPI.getPrestationTypes().then(setPrestationTypes).catch(console.error);
  }, []);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handlePrestationChange = (id: number, checked: boolean) => {
    const newIds = checked
      ? [...formData.prestation_type_ids, id]
      : formData.prestation_type_ids.filter((pid) => pid !== id);
    setFormData({ ...formData, prestation_type_ids: newIds });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess('');

    try {
      // Nettoie les champs vides
      const cleanData = {
        ...formData,
        last_name: formData.last_name || '',  // Optionnel
        prestation_type_ids: formData.prestation_type_ids.length ? formData.prestation_type_ids : undefined,
        agence_id: formData.agence_id ? parseInt(formData.agence_id) : undefined,
      };

      await authAPI.register(cleanData);
      setSuccess('Inscription réussie ! Vérifiez votre email pour validation admin.');
      setTimeout(() => router.push('/login'), 2000);  // Redir auto vers login
    } catch (err: any) {
      setError(err.message || 'Erreur lors de l\'inscription');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ 
      minHeight: '100vh', 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'center', 
      backgroundColor: '#f9fafb', 
      padding: '1.25rem' 
    }}>
      <div style={{ 
        maxWidth: '28rem', 
        width: '100%', 
        backgroundColor: 'white', 
        padding: '2rem', 
        borderRadius: '0.5rem', 
        boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)' 
      }}>
        <div style={{ textAlign: 'center', marginBottom: '1.5rem' }}>
          <h2 style={{ fontSize: '1.875rem', fontWeight: 'bold', color: '#333' }}>Inscription</h2>
          <p style={{ color: '#666', fontSize: '0.875rem' }}>Créez votre compte</p>
        </div>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {/* Username */}
          <input
            type="text"
            name="username"
            value={formData.username}
            onChange={handleChange}
            placeholder="Pseudo (requis)"
            required
            style={{ 
              padding: '0.75rem', 
              border: '1px solid #d1d5db', 
              borderRadius: '0.375rem', 
              fontSize: '1rem' 
            }}
          />

          {/* Prénom */}
          <input
            type="text"
            name="first_name"
            value={formData.first_name}
            onChange={handleChange}
            placeholder="Prénom (requis)"
            required
            style={{ 
              padding: '0.75rem', 
              border: '1px solid #d1d5db', 
              borderRadius: '0.375rem', 
              fontSize: '1rem' 
            }}
          />

          {/* Nom */}
          <input
            type="text"
            name="last_name"
            value={formData.last_name}
            onChange={handleChange}
            placeholder="Nom (optionnel)"
            style={{ 
              padding: '0.75rem', 
              border: '1px solid #d1d5db', 
              borderRadius: '0.375rem', 
              fontSize: '1rem' 
            }}
          />

          {/* Email */}
          <input
            type="email"
            name="email"
            value={formData.email}
            onChange={handleChange}
            placeholder="Email (requis)"
            required
            style={{ 
              padding: '0.75rem', 
              border: '1px solid #d1d5db', 
              borderRadius: '0.375rem', 
              fontSize: '1rem' 
            }}
          />

          {/* Poste */}
          <select
            name="poste"
            value={formData.poste}
            onChange={handleChange}
            required
            style={{ 
              padding: '0.75rem', 
              border: '1px solid #d1d5db', 
              borderRadius: '0.375rem', 
              fontSize: '1rem' 
            }}
          >
            <option value="COMM">Commercial</option>
            <option value="CA">CA</option>
            <option value="PROD">Prod</option>
          </select>

          {/* Agence */}
          <select
            name="agence_id"
            value={formData.agence_id}
            onChange={handleChange}
            style={{ 
              padding: '0.75rem', 
              border: '1px solid #d1d5db', 
              borderRadius: '0.375rem', 
              fontSize: '1rem' 
            }}
          >
            <option value="">Choisir une agence (optionnel)</option>
            {agences.map((agence: any) => (
              <option key={agence.id} value={agence.id}>
                {agence.name}
              </option>
            ))}
          </select>

          {/* Prestation Types (checkboxes) */}
          <div style={{ marginBottom: '1rem' }}>
            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 'bold' }}>Types de prestation (optionnel)</label>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {prestationTypes.map((prest: any) => (
                <label key={prest.id} style={{ display: 'flex', alignItems: 'center', cursor: 'pointer' }}>
                  <input
                    type="checkbox"
                    value={prest.id}
                    checked={formData.prestation_type_ids.includes(prest.id)}
                    onChange={(e) => handlePrestationChange(prest.id, e.target.checked)}
                    style={{ marginRight: '0.5rem' }}
                  />
                  {prest.name}
                </label>
              ))}
            </div>
          </div>

          {/* Password */}
          <input
            type="password"
            name="password"
            value={formData.password}
            onChange={handleChange}
            placeholder="Mot de passe (requis)"
            required
            style={{ 
              padding: '0.75rem', 
              border: '1px solid #d1d5db', 
              borderRadius: '0.375rem', 
              fontSize: '1rem' 
            }}
          />

          {/* Messages */}
          {error && (
            <div style={{ 
              backgroundColor: '#fee2e2', 
              border: '1px solid #fecaca', 
              color: '#dc2626', 
              padding: '0.75rem', 
              borderRadius: '0.375rem', 
              fontSize: '0.875rem' 
            }}>
              {error}
            </div>
          )}
          {success && (
            <div style={{ 
              backgroundColor: '#ecfdf5', 
              border: '1px solid #bbf7d0', 
              color: '#059669', 
              padding: '0.75rem', 
              borderRadius: '0.375rem', 
              fontSize: '0.875rem' 
            }}>
              {success}
            </div>
          )}

          {/* Bouton */}
          <button
            type="submit"
            disabled={loading}
            style={{ 
              padding: '0.75rem', 
              backgroundColor: loading ? '#9ca3af' : '#0080ff', 
              color: 'white', 
              border: 'none', 
              borderRadius: '0.375rem', 
              fontSize: '1rem', 
              cursor: loading ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.5rem'
            }}
          >
            {loading ? (
              <>
                <div style={{ width: '1rem', height: '1rem', border: '2px solid #ffffff', borderTop: '2px solid transparent', borderRadius: '50%', animation: 'spin 1s linear infinite' }} />
                Inscription en cours...
              </>
            ) : (
              'S\'inscrire'
            )}
          </button>
        </form>

        <div style={{ textAlign: 'center', marginTop: '1rem' }}>
          <a href="/login" style={{ color: '#0080ff', textDecoration: 'none' }}>
            Déjà un compte ? Se connecter
          </a>
        </div>
      </div>

      {/* Animation spinner pour loading (ajoute dans globals.css si tu veux global) */}
      <style jsx>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}