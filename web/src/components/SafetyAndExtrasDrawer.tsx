import React, { useEffect, useState } from 'react';
import { PhoneCall, QrCode, ShieldAlert, Smartphone, X } from 'lucide-react';
import { paathaApi } from '../services/api';
import { PaatuMascot } from './PaatuMascot';

interface SafetyAndExtrasModalProps {
  token: string | null;
  onClose: () => void;
  onOpenAuth: () => void;
}

export const SafetyAndExtrasModal: React.FC<SafetyAndExtrasModalProps> = ({
  token,
  onClose,
  onOpenAuth,
}) => {
  const [tab, setTab] = useState<'emergency' | 'sms' | 'wallet'>('emergency');
  const [contacts, setContacts] = useState<any>(null);
  const [stopCode, setStopCode] = useState('ALVA');
  const [smsRes, setSmsRes] = useState<any>(null);
  const [tickets, setTickets] = useState<any[]>([]);
  const [sosRecipient, setSosRecipient] = useState('Trusted Contact (+91-9876543210)');
  const [sosConsent, setSosConsent] = useState(false);
  const [sosResult, setSosResult] = useState<any>(null);

  useEffect(() => {
    paathaApi.getEmergencyContacts().then(setContacts).catch(() => {});
    if (token) {
      paathaApi.getTicketWallet(token).then((d) => setTickets(d.tickets || [])).catch(() => {});
    }
  }, [token]);

  const handleSmsLookup = async () => {
    if (!stopCode.trim()) return;
    const res = await paathaApi.smsDepartures(stopCode.trim());
    setSmsRes(res);
  };

  const handleTriggerSos = async () => {
    if (!token) return onOpenAuth();
    const res = await paathaApi.triggerSos(
      {
        latitude: 9.9816,
        longitude: 76.2999,
        recipients: [sosRecipient],
        consent_confirmed: sosConsent,
      },
      token
    );
    setSosResult(res);
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-panel" onClick={(e) => e.stopPropagation()}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <PaatuMascot mood="guide" size={44} />
            <div>
              <h3 style={{ margin: 0 }}>Kerala Travel Safety & Low-Connectivity Tools</h3>
              <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                Verified Emergency Numbers, SMS Stop Code Lookup & Ticket Wallet
              </div>
            </div>
          </div>
          <button className="icon-pill" onClick={onClose}><X size={16} /></button>
        </div>

        <div className="nav-tabs" style={{ marginBottom: 14, width: 'fit-content' }}>
          <button className={`nav-tab ${tab === 'emergency' ? 'active' : ''}`} onClick={() => setTab('emergency')}>
            <ShieldAlert size={14} /> Emergency & SOS
          </button>
          <button className={`nav-tab ${tab === 'sms' ? 'active' : ''}`} onClick={() => setTab('sms')}>
            <Smartphone size={14} /> SMS Stop Query
          </button>
          <button className={`nav-tab ${tab === 'wallet' ? 'active' : ''}`} onClick={() => setTab('wallet')}>
            <QrCode size={14} /> Ticket Wallet
          </button>
        </div>

        {tab === 'emergency' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
              {contacts?.disclaimer || 'Verified Kerala helplines.'}
            </div>
            {(contacts?.contacts || []).map((c: any) => (
              <div
                key={c.number}
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  padding: '9px 12px',
                  borderRadius: 12,
                  background: 'var(--bg-deep)',
                  border: '1px solid var(--border)',
                }}
              >
                <span style={{ fontSize: 13 }}>{c.service}</span>
                <a href={`tel:${c.number}`} className="btn-accent" style={{ padding: '5px 12px', textDecoration: 'none' }}>
                  <PhoneCall size={13} /> {c.number}
                </a>
              </div>
            ))}

            <div className="card" style={{ marginTop: 6 }}>
              <strong style={{ fontSize: 13 }}>In-App SOS Alert (Consent-Gated, FR-091)</strong>
              <input
                className="input-field"
                style={{ marginTop: 8, marginBottom: 8 }}
                value={sosRecipient}
                onChange={(e) => setSosRecipient(e.target.value)}
              />
              <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12, marginBottom: 8 }}>
                <input type="checkbox" checked={sosConsent} onChange={(e) => setSosConsent(e.target.checked)} />
                I explicitly consent to share my current coordinates with only the chosen contact above.
              </label>
              <button className="btn-secondary" disabled={!sosConsent} onClick={handleTriggerSos}>
                Send Test SOS to Chosen Contact
              </button>
              {sosResult && (
                <div style={{ fontSize: 12, marginTop: 8, color: 'var(--success)' }}>
                  Shared with: {sosResult.recipients?.join(', ')} — {sosResult.disclaimer}
                </div>
              )}
            </div>
          </div>
        )}

        {tab === 'sms' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
              Query next departures by stop code (supports basic phones via SMS/IVR without mobile data, FR-121).
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <input
                className="input-field"
                value={stopCode}
                onChange={(e) => setStopCode(e.target.value)}
                placeholder="Enter stop code (e.g. ALVA)"
              />
              <button className="btn-accent" onClick={handleSmsLookup}>Query</button>
            </div>
            {smsRes && (
              <div className="card" style={{ background: 'var(--bg-deep)' }}>
                <div style={{ fontFamily: 'monospace', fontSize: 13 }}>{smsRes.sms_text}</div>
              </div>
            )}
          </div>
        )}

        {tab === 'wallet' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {!token ? (
              <div style={{ textAlign: 'center', padding: 16 }}>
                <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 10 }}>
                  Sign in to view your capability-gated PAATHA tickets.
                </div>
                <button className="btn-accent" onClick={onOpenAuth}>Sign In</button>
              </div>
            ) : tickets.length === 0 ? (
              <div style={{ textAlign: 'center', padding: 12, color: 'var(--text-secondary)' }}>
                <PaatuMascot mood="thinking" size={56} label="No active tickets in your wallet yet." />
              </div>
            ) : (
              tickets.map((t) => (
                <div key={t.id} className="card" style={{ background: 'var(--bg-deep)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <strong>{t.ticket_code}</strong>
                    <span className="status-badge status-verified">{t.status}</span>
                  </div>
                  <div style={{ fontSize: 13, marginTop: 4 }}>{t.origin_name} → {t.destination_name}</div>
                  <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>₹{t.fare_amount_inr} · {t.pass_type}</div>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </div>
  );
};
