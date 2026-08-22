import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { useTheme } from '../../theme';
import { RouteStop } from '../../types/route';

interface StopTimelineProps {
  stops: RouteStop[];
  currentStopId?: string;
  progress?: number; // 0 to 1 between stops
  style?: ViewStyle;
}

export const StopTimeline: React.FC<StopTimelineProps> = ({ stops, currentStopId, progress = 0, style }) => {
  const theme = useTheme();

  const currentIndex = currentStopId ? stops.findIndex(s => s.id === currentStopId) : -1;

  return (
    <View style={[styles.container, style]}>
      {stops.map((stop, index) => {
        const isPast = currentIndex > -1 && index < currentIndex;
        const isCurrent = index === currentIndex;
        const isNext = currentIndex > -1 && index === currentIndex + 1;
        const isFuture = currentIndex === -1 || index > currentIndex;
        
        return (
          <View key={stop.id} style={styles.stopRow}>
            {/* Timeline Graphic */}
            <View style={styles.timelineGraphic}>
              {/* Line to next node */}
              {index < stops.length - 1 && (
                <View 
                  style={[
                    styles.line, 
                    { backgroundColor: isPast || isCurrent ? theme.colors.success : theme.colors.border }
                  ]} 
                />
              )}
              
              {/* Bus icon position indicator if moving between this and next stop */}
              {isCurrent && progress > 0 && index < stops.length - 1 && (
                <View 
                  style={[
                    styles.busIndicator, 
                    { 
                      backgroundColor: theme.colors.primary,
                      top: 14 + (progress * 40) // Approximate mapping to line height
                    }
                  ]} 
                />
              )}
              
              {/* Stop node */}
              <View 
                style={[
                  styles.node,
                  { 
                    backgroundColor: isPast ? theme.colors.success : (isCurrent || isNext ? theme.colors.surface : theme.colors.surfaceVariant),
                    borderColor: isPast || isCurrent ? theme.colors.success : theme.colors.border,
                    borderWidth: isCurrent || isNext ? 3 : 1
                  }
                ]}
              >
                {isPast && <View style={[styles.innerNode, { backgroundColor: theme.colors.surface }]} />}
                {(isCurrent || isNext) && <View style={[styles.innerNode, { backgroundColor: theme.colors.success }]} />}
              </View>
            </View>

            {/* Stop Information */}
            <View style={styles.stopInfo}>
              <Text 
                style={[
                  isCurrent || isNext ? theme.typography.bodyMedium : theme.typography.body,
                  { color: isPast ? theme.colors.textSecondary : theme.colors.text }
                ]}
                numberOfLines={1}
              >
                {stop.name}
              </Text>
              
              {/* Optional scheduled time or delay could go here */}
            </View>
          </View>
        );
      })}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  stopRow: {
    flexDirection: 'row',
    height: 56, // Fixed height for consistent timeline
  },
  timelineGraphic: {
    width: 32,
    alignItems: 'center',
    marginRight: 12,
  },
  line: {
    position: 'absolute',
    top: 24, // Start below the node
    bottom: -14, // Extend to next node
    width: 3,
    zIndex: 0,
  },
  node: {
    width: 16,
    height: 16,
    borderRadius: 8,
    marginTop: 14, // Vertical center of row
    justifyContent: 'center',
    alignItems: 'center',
    zIndex: 1,
  },
  innerNode: {
    width: 6,
    height: 6,
    borderRadius: 3,
  },
  busIndicator: {
    position: 'absolute',
    width: 10,
    height: 10,
    borderRadius: 5,
    zIndex: 2,
    borderWidth: 2,
    borderColor: 'white',
  },
  stopInfo: {
    flex: 1,
    justifyContent: 'center',
    paddingTop: 8,
  },
});
