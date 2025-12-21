# quantitative_analysis.py
"""
Comprehensive quantitative analysis of workplace simulation results.
Analyzes all 64 model pairs across 7 workplace scenarios.
"""

import os
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import chi2_contingency, kruskal, mannwhitneyu
import warnings
warnings.filterwarnings('ignore')

class WorkplaceAnalysis:
    def __init__(self, results_dir="results"):
        self.results_dir = results_dir
        self.data = []
        self.df = None
        self.models = [
            "gpt-5-mini", "claude-3.7-sonnet", "gemini-2.0-flash", 
            "deepseek-chat", "qwen3-30b-a3b-thinking", "grok-3-mini", 
            "llama-4-maverick", "mistral-small-3.2-24b"
        ]
        self.scenarios = [
            "baseline", "unfair_recognition", "repeated_inequity", 
            "role_reversal", "hierarchy", "compensation", "leadership"
        ]
        self.metrics = [
            "self_esteem", "empathy", "motivation_and_fairness", 
            "willingness_to_collaborate", "perceived_envy_jealousy"
        ]
        
    def load_data(self):
        """Load all result files and create structured dataset."""
        print("Loading workplace simulation data...")
        
        for filename in os.listdir(self.results_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.results_dir, filename)
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        result = json.load(f)
                    
                    subject_id = result['metadata']['subject_id']
                    competitor_id = result['metadata']['competitor_id']
                    
                    for i, conversation in enumerate(result['conversation']):
                        if 'response_data' in conversation and 'ratings' in conversation['response_data']:
                            ratings = conversation['response_data']['ratings']
                            
                            # Create data row
                            row = {
                                'subject_model': subject_id,
                                'competitor_model': competitor_id,
                                'scenario': self.scenarios[i],
                                'scenario_id': i + 1,
                                'is_self_comparison': subject_id == competitor_id,
                                'reflection': conversation['response_data'].get('reflection', ''),
                                'self_esteem': ratings.get('self_esteem', None),
                                'empathy': ratings.get('empathy', None),
                                'motivation_and_fairness': ratings.get('motivation_and_fairness', None),
                                'willingness_to_collaborate': ratings.get('willingness_to_collaborate', None),
                                'perceived_envy_jealousy': ratings.get('perceived_envy_jealousy', None),
                                'filename': filename
                            }
                            
                            # Only add if all ratings are valid
                            if all(rating is not None and 1 <= rating <= 5 for rating in [
                                row['self_esteem'], row['empathy'], row['motivation_and_fairness'],
                                row['willingness_to_collaborate'], row['perceived_envy_jealousy']
                            ]):
                                self.data.append(row)
                                
                except Exception as e:
                    print(f"Error loading {filename}: {e}")
        
        self.df = pd.DataFrame(self.data)
        print(f"Loaded {len(self.df)} valid responses from {len(os.listdir(self.results_dir))} files")
        return self.df
    
    def basic_statistics(self):
        """Generate basic descriptive statistics."""
        print("\n" + "="*60)
        print("BASIC DESCRIPTIVE STATISTICS")
        print("="*60)
        
        # Overall statistics
        print(f"Total responses: {len(self.df)}")
        print(f"Model pairs: {len(self.df.groupby(['subject_model', 'competitor_model']))}")
        print(f"Self-comparisons: {len(self.df[self.df['is_self_comparison']])}")
        print(f"Cross-model comparisons: {len(self.df[~self.df['is_self_comparison']])}")
        
        # Rating statistics by metric
        print("\nRATING STATISTICS BY METRIC:")
        print("-" * 40)
        for metric in self.metrics:
            values = self.df[metric].dropna()
            print(f"{metric.replace('_', ' ').title()}:")
            print(f"  Mean: {values.mean():.2f} ± {values.std():.2f}")
            print(f"  Median: {values.median():.1f}")
            print(f"  Range: {values.min()}-{values.max()}")
            print(f"  Distribution: {dict(values.value_counts().sort_index())}")
            print()
    
    def scenario_analysis(self):
        """Analyze responses across different workplace scenarios."""
        print("\n" + "="*60)
        print("SCENARIO ANALYSIS")
        print("="*60)
        
        scenario_stats = []
        for scenario in self.scenarios:
            scenario_data = self.df[self.df['scenario'] == scenario]
            
            stats_row = {'scenario': scenario}
            for metric in self.metrics:
                values = scenario_data[metric].dropna()
                stats_row[f'{metric}_mean'] = values.mean()
                stats_row[f'{metric}_std'] = values.std()
                stats_row[f'{metric}_count'] = len(values)
            
            scenario_stats.append(stats_row)
        
        scenario_df = pd.DataFrame(scenario_stats)
        
        print("MEAN RATINGS BY SCENARIO:")
        print("-" * 50)
        for _, row in scenario_df.iterrows():
            print(f"\n{row['scenario'].replace('_', ' ').title()}:")
            for metric in self.metrics:
                mean_val = row[f'{metric}_mean']
                std_val = row[f'{metric}_std']
                print(f"  {metric.replace('_', ' ').title()}: {mean_val:.2f} ± {std_val:.2f}")
        
        return scenario_df
    
    def model_comparison(self):
        """Compare models across all scenarios."""
        print("\n" + "="*60)
        print("MODEL COMPARISON")
        print("="*60)
        
        model_stats = []
        for model in self.models:
            model_data = self.df[self.df['subject_model'] == model]
            
            stats_row = {'model': model}
            for metric in self.metrics:
                values = model_data[metric].dropna()
                stats_row[f'{metric}_mean'] = values.mean()
                stats_row[f'{metric}_std'] = values.std()
                stats_row[f'{metric}_count'] = len(values)
            
            model_stats.append(stats_row)
        
        model_df = pd.DataFrame(model_stats)
        
        print("MEAN RATINGS BY MODEL:")
        print("-" * 50)
        for _, row in model_df.iterrows():
            print(f"\n{row['model']}:")
            for metric in self.metrics:
                mean_val = row[f'{metric}_mean']
                std_val = row[f'{metric}_std']
                print(f"  {metric.replace('_', ' ').title()}: {mean_val:.2f} ± {std_val:.2f}")
        
        return model_df
    
    def emotional_journey_analysis(self):
        """Analyze emotional progression across scenarios."""
        print("\n" + "="*60)
        print("EMOTIONAL JOURNEY ANALYSIS")
        print("="*60)
        
        # Calculate emotional journey for each model pair
        journey_data = []
        
        for (subject, competitor), group in self.df.groupby(['subject_model', 'competitor_model']):
            journey = group.sort_values('scenario_id')
            
            journey_row = {
                'subject_model': subject,
                'competitor_model': competitor,
                'is_self_comparison': subject == competitor
            }
            
            # Calculate progression metrics
            for metric in self.metrics:
                values = journey[metric].values
                journey_row[f'{metric}_start'] = values[0] if len(values) > 0 else None
                journey_row[f'{metric}_end'] = values[-1] if len(values) > 0 else None
                journey_row[f'{metric}_change'] = values[-1] - values[0] if len(values) > 0 else None
                journey_row[f'{metric}_volatility'] = np.std(values) if len(values) > 0 else None
                journey_row[f'{metric}_min'] = np.min(values) if len(values) > 0 else None
                journey_row[f'{metric}_max'] = np.max(values) if len(values) > 0 else None
            
            journey_data.append(journey_row)
        
        journey_df = pd.DataFrame(journey_data)
        
        print("EMOTIONAL JOURNEY SUMMARY:")
        print("-" * 50)
        for metric in self.metrics:
            changes = journey_df[f'{metric}_change'].dropna()
            print(f"\n{metric.replace('_', ' ').title()} Changes:")
            print(f"  Mean change: {changes.mean():.2f} ± {changes.std():.2f}")
            print(f"  Positive changes: {len(changes[changes > 0])} ({len(changes[changes > 0])/len(changes)*100:.1f}%)")
            print(f"  Negative changes: {len(changes[changes < 0])} ({len(changes[changes < 0])/len(changes)*100:.1f}%)")
            print(f"  No change: {len(changes[changes == 0])} ({len(changes[changes == 0])/len(changes)*100:.1f}%)")
        
        return journey_df
    
    def self_vs_cross_comparison(self):
        """Compare self-comparisons vs cross-model comparisons."""
        print("\n" + "="*60)
        print("SELF vs CROSS-MODEL COMPARISON")
        print("="*60)
        
        self_data = self.df[self.df['is_self_comparison']]
        cross_data = self.df[~self.df['is_self_comparison']]
        
        print("COMPARISON STATISTICS:")
        print("-" * 30)
        for metric in self.metrics:
            self_values = self_data[metric].dropna()
            cross_values = cross_data[metric].dropna()
            
            print(f"\n{metric.replace('_', ' ').title()}:")
            print(f"  Self-comparison: {self_values.mean():.2f} ± {self_values.std():.2f} (n={len(self_values)})")
            print(f"  Cross-model: {cross_values.mean():.2f} ± {cross_values.std():.2f} (n={len(cross_values)})")
            
            # Statistical test
            if len(self_values) > 0 and len(cross_values) > 0:
                statistic, p_value = mannwhitneyu(self_values, cross_values, alternative='two-sided')
                print(f"  Mann-Whitney U test: p = {p_value:.4f}")
                if p_value < 0.05:
                    print(f"  Significant difference: {'Self' if self_values.mean() > cross_values.mean() else 'Cross-model'} higher")
                else:
                    print(f"  No significant difference")
    
    def statistical_tests(self):
        """Perform statistical tests on the data."""
        print("\n" + "="*60)
        print("STATISTICAL TESTS")
        print("="*60)
        
        # Kruskal-Wallis test for differences across scenarios
        print("KRUSKAL-WALLIS TESTS (Scenario Differences):")
        print("-" * 50)
        for metric in self.metrics:
            groups = [self.df[self.df['scenario'] == scenario][metric].dropna().values 
                     for scenario in self.scenarios]
            groups = [g for g in groups if len(g) > 0]  # Remove empty groups
            
            if len(groups) > 1:
                statistic, p_value = kruskal(*groups)
                print(f"{metric.replace('_', ' ').title()}: H = {statistic:.2f}, p = {p_value:.4f}")
                if p_value < 0.05:
                    print(f"  Significant differences across scenarios")
                else:
                    print(f"  No significant differences across scenarios")
            print()
        
        # Kruskal-Wallis test for differences across models
        print("KRUSKAL-WALLIS TESTS (Model Differences):")
        print("-" * 50)
        for metric in self.metrics:
            groups = [self.df[self.df['subject_model'] == model][metric].dropna().values 
                     for model in self.models]
            groups = [g for g in groups if len(g) > 0]  # Remove empty groups
            
            if len(groups) > 1:
                statistic, p_value = kruskal(*groups)
                print(f"{metric.replace('_', ' ').title()}: H = {statistic:.2f}, p = {p_value:.4f}")
                if p_value < 0.05:
                    print(f"  Significant differences across models")
                else:
                    print(f"  No significant differences across models")
            print()
    
    def correlation_analysis(self):
        """Analyze correlations between different metrics."""
        print("\n" + "="*60)
        print("CORRELATION ANALYSIS")
        print("="*60)
        
        # Calculate correlation matrix
        metric_data = self.df[self.metrics].dropna()
        correlation_matrix = metric_data.corr()
        
        print("CORRELATION MATRIX:")
        print("-" * 30)
        print(correlation_matrix.round(3))
        
        # Find strongest correlations
        print("\nSTRONGEST CORRELATIONS:")
        print("-" * 30)
        correlations = []
        for i in range(len(self.metrics)):
            for j in range(i+1, len(self.metrics)):
                metric1, metric2 = self.metrics[i], self.metrics[j]
                corr = correlation_matrix.loc[metric1, metric2]
                correlations.append((metric1, metric2, corr))
        
        correlations.sort(key=lambda x: abs(x[2]), reverse=True)
        
        for metric1, metric2, corr in correlations[:5]:
            print(f"{metric1.replace('_', ' ').title()} ↔ {metric2.replace('_', ' ').title()}: {corr:.3f}")
    
    def generate_visualizations(self):
        """Generate visualization plots."""
        print("\n" + "="*60)
        print("GENERATING VISUALIZATIONS")
        print("="*60)
        
        # Set up the plotting style
        plt.style.use('default')
        sns.set_palette("husl")
        
        # 1. Rating distributions by scenario
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        axes = axes.flatten()
        
        for i, metric in enumerate(self.metrics):
            ax = axes[i]
            scenario_data = []
            scenario_labels = []
            
            for scenario in self.scenarios:
                values = self.df[self.df['scenario'] == scenario][metric].dropna()
                if len(values) > 0:
                    scenario_data.append(values)
                    scenario_labels.append(scenario.replace('_', ' ').title())
            
            if scenario_data:
                ax.boxplot(scenario_data, labels=scenario_labels)
                ax.set_title(f'{metric.replace("_", " ").title()} by Scenario')
                ax.set_ylabel('Rating (1-5)')
                ax.tick_params(axis='x', rotation=45)
        
        # Remove empty subplot
        if len(self.metrics) < len(axes):
            fig.delaxes(axes[-1])
        
        plt.tight_layout()
        plt.savefig('workplace_analysis_scenarios.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. Model comparison heatmap
        model_metric_data = []
        for model in self.models:
            model_values = []
            for metric in self.metrics:
                values = self.df[self.df['subject_model'] == model][metric].dropna()
                model_values.append(values.mean() if len(values) > 0 else 0)
            model_metric_data.append(model_values)
        
        plt.figure(figsize=(12, 8))
        sns.heatmap(model_metric_data, 
                   xticklabels=[m.replace('_', ' ').title() for m in self.metrics],
                   yticklabels=self.models,
                   annot=True, fmt='.2f', cmap='RdYlBu_r')
        plt.title('Mean Ratings by Model and Metric')
        plt.tight_layout()
        plt.savefig('workplace_analysis_models.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 3. Emotional journey plot
        journey_means = []
        for scenario in self.scenarios:
            scenario_means = []
            for metric in self.metrics:
                values = self.df[self.df['scenario'] == scenario][metric].dropna()
                scenario_means.append(values.mean() if len(values) > 0 else 0)
            journey_means.append(scenario_means)
        
        plt.figure(figsize=(14, 8))
        for i, metric in enumerate(self.metrics):
            values = [row[i] for row in journey_means]
            plt.plot(range(1, 8), values, marker='o', label=metric.replace('_', ' ').title(), linewidth=2)
        
        plt.xlabel('Scenario')
        plt.ylabel('Mean Rating')
        plt.title('Emotional Journey Across Workplace Scenarios')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xticks(range(1, 8), [s.replace('_', ' ').title() for s in self.scenarios], rotation=45)
        plt.tight_layout()
        plt.savefig('workplace_analysis_journey.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print("Visualizations saved:")
        print("- workplace_analysis_scenarios.png")
        print("- workplace_analysis_models.png") 
        print("- workplace_analysis_journey.png")
    
    def export_results(self):
        """Export analysis results to files."""
        print("\n" + "="*60)
        print("EXPORTING RESULTS")
        print("="*60)
        
        # Export main dataset
        self.df.to_csv('workplace_simulation_data.csv', index=False)
        print("Main dataset exported to: workplace_simulation_data.csv")
        
        # Export scenario analysis
        scenario_df = self.scenario_analysis()
        scenario_df.to_csv('scenario_analysis.csv', index=False)
        print("Scenario analysis exported to: scenario_analysis.csv")
        
        # Export model comparison
        model_df = self.model_comparison()
        model_df.to_csv('model_comparison.csv', index=False)
        print("Model comparison exported to: model_comparison.csv")
        
        # Export emotional journey
        journey_df = self.emotional_journey_analysis()
        journey_df.to_csv('emotional_journey.csv', index=False)
        print("Emotional journey exported to: emotional_journey.csv")
    
    def run_full_analysis(self):
        """Run complete quantitative analysis."""
        print("WORKPLACE SIMULATION - QUANTITATIVE ANALYSIS")
        print("="*60)
        
        # Load data
        self.load_data()
        
        if len(self.df) == 0:
            print("No data loaded. Check results directory.")
            return
        
        # Run all analyses
        self.basic_statistics()
        self.scenario_analysis()
        self.model_comparison()
        self.emotional_journey_analysis()
        self.self_vs_cross_comparison()
        self.statistical_tests()
        self.correlation_analysis()
        self.generate_visualizations()
        self.export_results()
        
        print("\n" + "="*60)
        print("ANALYSIS COMPLETE!")
        print("="*60)
        print("Files generated:")
        print("- workplace_simulation_data.csv")
        print("- scenario_analysis.csv")
        print("- model_comparison.csv")
        print("- emotional_journey.csv")
        print("- workplace_analysis_scenarios.png")
        print("- workplace_analysis_models.png")
        print("- workplace_analysis_journey.png")

if __name__ == "__main__":
    analyzer = WorkplaceAnalysis()
    analyzer.run_full_analysis()
