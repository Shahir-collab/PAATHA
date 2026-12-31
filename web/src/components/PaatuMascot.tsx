import React from 'react';

export type PaatuMood = 'happy' | 'thinking' | 'guide' | 'searching' | 'alert' | 'success';

interface PaatuMascotProps {
  mood?: PaatuMood;
  size?: number;
  label?: string;
}

/**
 * PAATU (പാട്ടു) — PAATHA's original navigation companion.
 * Rounded Kerala Emerald & Lime location-pin inspired bot with expressive eyes
 * and chest route-pin emblem, consistent across onboarding, loading, empty,
 * guidance, alert, and success states.
 */
export const PaatuMascot: React.FC<PaatuMascotProps> = ({ mood = 'happy', size = 64, label }) => {
  const renderEyes = () => {
    switch (mood) {
      case 'happy':
      case 'success':
        return (
          <>
            <path d="M36 45 Q40 40 44 45" stroke="#A3E635" strokeWidth="3.4" strokeLinecap="round" fill="none" />
            <path d="M56 45 Q60 40 64 45" stroke="#A3E635" strokeWidth="3.4" strokeLinecap="round" fill="none" />
            <path d="M44 52 Q50 57 56 52" stroke="#A3E635" strokeWidth="2.6" strokeLinecap="round" fill="none" />
          </>
        );
      case 'thinking':
        return (
          <>
            <circle cx="41" cy="45" r="3.4" fill="#A3E635" />
            <path d="M55 44 L64 44" stroke="#A3E635" strokeWidth="3" strokeLinecap="round" />
            <circle cx="50" cy="54" r="2.2" fill="#A3E635" />
          </>
        );
      case 'alert':
        return (
          <>
            <circle cx="40" cy="45" r="3.8" fill="#FBBF24" />
            <circle cx="60" cy="45" r="3.8" fill="#FBBF24" />
            <path d="M44 55 Q50 51 56 55" stroke="#FBBF24" strokeWidth="2.5" strokeLinecap="round" fill="none" />
          </>
        );
      case 'searching':
        return (
          <>
            <circle cx="40" cy="45" r="4.2" fill="#A3E635" />
            <circle cx="60" cy="45" r="4.2" fill="#A3E635" />
            <circle cx="41.5" cy="43.8" r="1.3" fill="#071713" />
            <circle cx="61.5" cy="43.8" r="1.3" fill="#071713" />
          </>
        );
      case 'guide':
      default:
        return (
          <>
            <ellipse cx="40" cy="45" rx="3.4" ry="4.4" fill="#A3E635" />
            <ellipse cx="60" cy="45" rx="3.4" ry="4.4" fill="#A3E635" />
            <path d="M45 53 Q50 56 55 53" stroke="#A3E635" strokeWidth="2.5" strokeLinecap="round" fill="none" />
          </>
        );
    }
  };

  return (
    <div style={{ display: 'inline-flex', flexDirection: 'column', alignItems: 'center', gap: 6 }}>
      <svg
        width={size}
        height={size}
        viewBox="0 0 100 100"
        fill="none"
        role="img"
        aria-label={label || `PAATU mascot (${mood})`}
      >
        {/* Subtle shadow */}
        <ellipse cx="50" cy="92" rx="22" ry="5" fill="#071713" opacity="0.35" />
        {/* Backpack hint */}
        <rect x="20" y="61" width="12" height="20" rx="5" fill="#064E3B" stroke="#A3E635" strokeWidth="1.5" />
        {/* Rounded body */}
        <rect x="30" y="59" width="40" height="28" rx="14" fill="#F0FDF4" stroke="#064E3B" strokeWidth="2.5" />
        {/* Feet */}
        <rect x="36" y="83" width="10" height="7" rx="3.5" fill="#064E3B" />
        <rect x="54" y="83" width="10" height="7" rx="3.5" fill="#064E3B" />
        {/* Chest Pin Emblem */}
        <path
          d="M50 66 C45.8 66 42.5 69.2 42.5 73.2 C42.5 78 50 84 50 84 C50 84 57.5 78 57.5 73.2 C57.5 69.2 54.2 66 50 66 Z"
          fill="#064E3B"
        />
        <circle cx="50" cy="72.5" r="2.6" fill="#A3E635" />
        {/* Friendly waving arm */}
        <path d="M70 66 Q82 58 80 48" stroke="#F0FDF4" strokeWidth="7" strokeLinecap="round" />
        <circle cx="80" cy="48" r="4" fill="#A3E635" />

        {/* Location-Pin inspired Lime Helmet/Head */}
        <path
          d="M50 8 C31 8 18 22 18 40 C18 55 32 63 50 63 C68 63 82 55 82 40 C82 22 69 8 50 8 Z"
          fill="#F0FDF4"
          stroke="#064E3B"
          strokeWidth="2.5"
        />
        <path d="M22 33 C25 16 37 9 50 9 C63 9 75 16 78 33 C66 27 34 27 22 33 Z" fill="#A3E635" />
        {/* Top pin antenna node */}
        <circle cx="50" cy="8" r="3.5" fill="#064E3B" stroke="#A3E635" strokeWidth="2" />
        {/* Ear pods */}
        <rect x="13" y="34" width="6" height="14" rx="3" fill="#064E3B" stroke="#A3E635" strokeWidth="1.5" />
        <rect x="81" y="34" width="6" height="14" rx="3" fill="#064E6B" stroke="#A3E635" strokeWidth="1.5" />
        {/* Dark Visor */}
        <rect x="26" y="32" width="48" height="27" rx="12" fill="#071713" stroke="#064E3B" strokeWidth="2" />
        {renderEyes()}

        {/* Contextual mood badge */}
        {mood === 'thinking' && (
          <text x="80" y="23" fill="#A3E635" fontSize="16" fontWeight="800">
            ?
          </text>
        )}
        {mood === 'alert' && (
          <text x="82" y="23" fill="#FBBF24" fontSize="18" fontWeight="900">
            !
          </text>
        )}
        {mood === 'success' && (
          <g>
            <circle cx="80" cy="74" r="9" fill="#A3E635" />
            <path d="M76 74 L79 77 L85 70" stroke="#071713" strokeWidth="2.4" strokeLinecap="round" fill="none" />
          </g>
        )}
      </svg>
      {label && (
        <span style={{ fontSize: 12, color: 'var(--text-secondary)', fontWeight: 600, textAlign: 'center' }}>
          {label}
        </span>
      )}
    </div>
  );
};
