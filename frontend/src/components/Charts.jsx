import React from 'react';
import Plot from 'react-plotly.js';
import { useTranslation } from 'react-i18next';

const Charts = ({ imrStats, violations, data }) => {
  const { t } = useTranslation();

  if (!imrStats || !data) return null;

  const n = data.length;
  const x = Array.from({ length: n }, (_, i) => i + 1);

  // Helper to create violation markers
  const getViolationMarkers = (chartType) => {
    // violations is a dict: rule_id -> list of indices
    // We want to combine all indices for the chart
    // Note: Nelson rules are usually for I-Chart.
    if (chartType === 'mr') return [];

    let allViolations = new Set();
    Object.values(violations).forEach(indices => {
        indices.forEach(idx => allViolations.add(idx));
    });

    const violationIndices = Array.from(allViolations).sort((a, b) => a - b);
    const violationX = violationIndices.map(i => x[i]);
    const violationY = violationIndices.map(i => data[i]);

    return {
        x: violationX,
        y: violationY,
        mode: 'markers',
        type: 'scatter',
        name: t('violations'),
        marker: { color: 'red', size: 10, symbol: 'circle-open' },
        hoverinfo: 'text',
        text: violationIndices.map(i => {
             // Find which rules triggered this point
             const triggers = [];
             Object.entries(violations).forEach(([rule, indices]) => {
                 if (indices.includes(i)) triggers.push(`Rule ${rule}`);
             });
             return triggers.join(', ');
        })
    };
  };

  const iChartLayout = {
    title: t('i_chart'),
    autosize: true,
    margin: { t: 40, b: 40, l: 40, r: 20 },
    showlegend: true,
    xaxis: { title: t('index_header') },
    yaxis: { title: t('value_header') },
    shapes: [
      // Mean Line
      {
        type: 'line',
        x0: x[0],
        y0: imrStats.mean,
        x1: x[n - 1],
        y1: imrStats.mean,
        line: { color: 'green', width: 2 }
      },
      // UCL
      {
        type: 'line',
        x0: x[0],
        y0: imrStats.ucl_i,
        x1: x[n - 1],
        y1: imrStats.ucl_i,
        line: { color: 'red', width: 2, dash: 'dash' }
      },
      // LCL
      {
        type: 'line',
        x0: x[0],
        y0: imrStats.lcl_i,
        x1: x[n - 1],
        y1: imrStats.lcl_i,
        line: { color: 'red', width: 2, dash: 'dash' }
      }
    ]
  };

  const mrChartLayout = {
    title: t('mr_chart'),
    autosize: true,
    margin: { t: 40, b: 40, l: 40, r: 20 },
    showlegend: false,
    xaxis: { title: t('index_header') },
    yaxis: { title: 'Range' },
    shapes: [
        // MR Bar
      {
        type: 'line',
        x0: x[1], // Start from 2nd point as MR[0] is null
        y0: imrStats.mr_bar,
        x1: x[n - 1],
        y1: imrStats.mr_bar,
        line: { color: 'green', width: 2 }
      },
      // UCL MR
      {
        type: 'line',
        x0: x[1],
        y0: imrStats.ucl_mr,
        x1: x[n - 1],
        y1: imrStats.ucl_mr,
        line: { color: 'red', width: 2, dash: 'dash' }
      },
       // LCL MR
       {
        type: 'line',
        x0: x[1],
        y0: imrStats.lcl_mr,
        x1: x[n - 1],
        y1: imrStats.lcl_mr,
        line: { color: 'red', width: 2, dash: 'dash' }
      }
    ]
  };

  const violationTrace = getViolationMarkers('i');

  return (
    <div className="space-y-8">
      <div className="bg-white p-4 rounded-lg shadow-md">
        <Plot
          data={[
            {
              x: x,
              y: data,
              type: 'scatter',
              mode: 'lines+markers',
              name: 'Data',
              line: { color: 'blue' }
            },
            violationTrace
          ]}
          layout={iChartLayout}
          useResizeHandler={true}
          style={{ width: '100%', height: '400px' }}
        />
      </div>

      <div className="bg-white p-4 rounded-lg shadow-md">
         <Plot
          data={[
            {
              x: x.slice(1), // MR starts from index 1
              y: imrStats.mr_values.slice(1),
              type: 'scatter',
              mode: 'lines+markers',
              name: 'Moving Range',
              line: { color: 'orange' }
            }
          ]}
          layout={mrChartLayout}
          useResizeHandler={true}
          style={{ width: '100%', height: '400px' }}
        />
      </div>
    </div>
  );
};

export default Charts;
