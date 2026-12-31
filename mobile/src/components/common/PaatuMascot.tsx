import React from 'react';
import { View, Text } from 'react-native';
import Svg, { Circle, Ellipse, Path, Rect, G, Text as SvgText } from 'react-native-svg';

export type PaatuMood = 'happy' | 'thinking' | 'guide' | 'searching' | 'alert' | 'success';

interface PaatuMascotProps {
  mood?: PaatuMood;
  size?: number;
  label?: string;
}

export const PaatuMascot: React.FC<PaatuMascotProps> = ({ mood = 'happy', size = 72, label }) => {
  return (
    <View style={{ alignItems: 'center', gap: 6 }}>
      <Svg width={size} height={size} viewBox="0 0 100 100">
        <Ellipse cx="50" cy="92" rx="22" ry="5" fill="#071713" opacity={0.35} />
        <Rect x="20" y="61" width="12" height="20" rx="5" fill="#064E3B" stroke="#A3E635" strokeWidth="1.5" />
        <Rect x="30" y="59" width="40" height="28" rx="14" fill="#F0FDF4" stroke="#064E3B" strokeWidth="2.5" />
        <Rect x="36" y="83" width="10" height="7" rx="3.5" fill="#064E3B" />
        <Rect x="54" y="83" width="10" height="7" rx="3.5" fill="#064E3B" />
        <Path
          d="M50 66 C45.8 66 42.5 69.2 42.5 73.2 C42.5 78 50 84 50 84 C50 84 57.5 78 57.5 73.2 C57.5 69.2 54.2 66 50 66 Z"
          fill="#064E3B"
        />
        <Circle cx="50" cy="72.5" r="2.6" fill="#A3E635" />
        <Path d="M70 66 Q82 58 80 48" stroke="#F0FDF4" strokeWidth="7" strokeLinecap="round" fill="none" />
        <Circle cx="80" cy="48" r="4" fill="#A3E635" />
        <Path
          d="M50 8 C31 8 18 22 18 40 C18 55 32 63 50 63 C68 63 82 55 82 40 C82 22 69 8 50 8 Z"
          fill="#F0FDF4"
          stroke="#064E3B"
          strokeWidth="2.5"
        />
        <Path d="M22 33 C25 16 37 9 50 9 C63 9 75 16 78 33 C66 27 34 27 22 33 Z" fill="#A3E635" />
        <Circle cx="50" cy="8" r="3.5" fill="#064E3B" stroke="#A3E635" strokeWidth="2" />
        <Rect x="13" y="34" width="6" height="14" rx="3" fill="#064E3B" stroke="#A3E635" strokeWidth="1.5" />
        <Rect x="81" y="34" width="6" height="14" rx="3" fill="#064E3B" stroke="#A3E635" strokeWidth="1.5" />
        <Rect x="26" y="32" width="48" height="27" rx="12" fill="#071713" stroke="#064E3B" strokeWidth="2" />

        {mood === 'happy' || mood === 'success' ? (
          <G>
            <Path d="M36 45 Q40 40 44 45" stroke="#A3E635" strokeWidth="3.2" strokeLinecap="round" fill="none" />
            <Path d="M56 45 Q60 40 64 45" stroke="#A3E635" strokeWidth="3.2" strokeLinecap="round" fill="none" />
            <Path d="M44 52 Q50 57 56 52" stroke="#A3E635" strokeWidth="2.5" strokeLinecap="round" fill="none" />
          </G>
        ) : mood === 'alert' ? (
          <G>
            <Circle cx="40" cy="45" r="3.8" fill="#FBBF24" />
            <Circle cx="60" cy="45" r="3.8" fill="#FBBF24" />
            <Path d="M44 55 Q50 51 56 55" stroke="#FBBF24" strokeWidth="2.5" strokeLinecap="round" fill="none" />
          </G>
        ) : (
          <G>
            <Ellipse cx="40" cy="45" rx="3.4" ry="4.4" fill="#A3E635" />
            <Ellipse cx="60" cy="45" rx="3.4" ry="4.4" fill="#A3E635" />
            <Path d="M45 53 Q50 56 55 53" stroke="#A3E635" strokeWidth="2.5" strokeLinecap="round" fill="none" />
          </G>
        )}

        {mood === 'thinking' && (
          <SvgText x="80" y="23" fill="#A3E635" fontSize="16" fontWeight="800">
            ?
          </SvgText>
        )}
        {mood === 'alert' && (
          <SvgText x="82" y="23" fill="#FBBF24" fontSize="18" fontWeight="900">
            !
          </SvgText>
        )}
      </Svg>
      {label ? (
        <Text style={{ fontSize: 12, color: '#9CB8A9', fontWeight: '600', textAlign: 'center' }}>{label}</Text>
      ) : null}
    </View>
  );
};
