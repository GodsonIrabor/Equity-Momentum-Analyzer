import yfinance as yf 
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import json


#Creating the sector monmentum analyzer class
#within this we will fetch the data, calculate
#the relevant metrics and then create a ranking system for 
#further analysis
class SectorMoM:
    def __init__(self, weights_dict, benchmark="XLE", start_date="2026-01-01"):
        self.weights = {k: v for k, v in weights_dict.items() if k not in ['IXPM6', '-']}
        self.tickers = list(weights_dict.keys())
        self.benchmark = benchmark
        self.all_symbols = self.tickers + [benchmark]
        self.start_date = start_date

        # Once initialized we will fetch the data
        self.df = self._fetch_data()
        #creating the fetch data function entirely
    def _fetch_data(self):
        print(f"Data for {len(self.all_symbols)} symbols from {self.start_date}.")
        raw_df = yf.download(self.all_symbols, start=self.start_date, multi_level_index=False)

        #creating if else function to handle data if forward fill is required 
        # and to drop NaN values
        if isinstance(raw_df.columns, pd.MultiIndex):
            df = raw_df.xs('Close', axis=1, level=0)
        else:
            df = raw_df['Close']
        df = df.ffill()
        df = df.dropna(axis=1, how='all')
        df = df.dropna(axis=0, how='any')
        return df

    def _calculate_metrics(self, price_data):
        #Helper method created to calculate return, vol
        #momentum score for a specific time frame essentially the 
        # the thought enginge
        if price_data.empty:
            return pd.Series(), pd.Series(), pd.Series()
        returns = price_data.pct_change().dropna()
        
        total_ret = (price_data.iloc[-1] / price_data.iloc[0]) - 1

        #Annual Vol calc
        annual_vol = returns.std() * np.sqrt(252)

        #This will handle edge case where vol is 0 to avoid division by zero warnings
        # this is a proactive measure
        annual_vol = annual_vol.replace(0, np.nan)
        #calculating momentum score =  *return/risk
        mom_score = total_ret / annual_vol

        #forces index aligenment by keeping the metrics to ticker symbols
        total_ret.index = price_data.columns
        annual_vol.index = price_data.columns
        mom_score.index = price_data.columns

        return total_ret, annual_vol, mom_score

    def get_ytd_performance(self):
        

    #This function develops the main YTD performance of the constituents and benchmark
        total_ret, annual_vol, mom_score = self._calculate_metrics(self.df)
        self.xle_ytd_return = round(float(total_ret.get(self.benchmark, 0) * 100), 2)
        standings = pd.DataFrame({
            'ETF Weight (%)': pd.Series(self.weights),
            'Return (%)': (total_ret * 100).round(2),
            'Risk (Vol %)': (annual_vol * 100).round(2),
            'Mom Score': mom_score.round(3)

    })
        # Placing a placeholder weight for the benchmark row so it doesnt show as nan
        if self.benchmark in standings.index:
            standings.at[self.benchmark, 'ETF Weight (%)'] = 0.000000

#we now sort by momentum score, then return 
#providing a sideby side snapshot of performance and momentum
        standings = standings.sort_values(by=['Mom Score', 'Return (%)'], ascending=[False, False])
        standings.insert(0, 'Rank', range(1, len(standings) +1))

        return standings
    
     
    def grab_time_horizons(self):

    #Calculating momentum scores across standard time trailing time horizons
    # Trading day conversions -> 1M ~ 21d, 3M ~ 63d, 6M 126d

        horizons = {
            '1- Month':21,
        '3- Month':63,
        '6- Month':126,
        'YTD':len(self.df)

        
    }

        results = {}
        for name, days in horizons.items():
        # We restrict the lookback window to the available data length
            actual_days = min(days, len(self.df)) # this says the minimum days are the actual days

        #We implement variables to slice the data frame for a specific look back period
            sliced_df = self.df.iloc[-actual_days:]
            _, _, mom_score = self._calculate_metrics(sliced_df)

            results[f'{name} MoM Score'] =mom_score.round(3)

    # Combine everything into one single dataframe for visualization and manipulation
        horizon_df = pd.DataFrame(results)

    #Develop a Composite Score(Average of all horizons) to create overall ranking
    # this is an industry standard that sort of gives a baseline and will help in the production of residuals
        horizon_df['Composite Score'] = horizon_df.mean(axis=1).round(3)
        horizon_df = horizon_df.sort_values(by='Composite Score', ascending=False)
        horizon_df.insert(0, 'Rank',range(1, len(horizon_df) +1))

        return horizon_df
    def plot_performance(self, standings, top_n=3):
        #Plots cum returns of the benchmark, top 3 and bottom laggard)
        returns = self.df.pct_change().dropna()
        cum_growth = (1 + returns).cumprod() - 1

        plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
        fig, ax = plt.subplots(figsize=(12, 6.5))
        last_date = cum_growth.index[-1]
        plot_items = []
    #Creating the benchmark line for reference point this will help us gauge how consistuents performance is relative to benchmark 
        bench_val = float(cum_growth[self.benchmark].iloc[-1]* 100)
        h_bench, = ax.plot(cum_growth.index, cum_growth[self.benchmark] * 100, 
                color='darkolivegreen', lw=4, zorder=10)
        plot_items.append((bench_val, h_bench, f'{self.benchmark}: {bench_val:+.2f}% (Sector Avg)'))

        #filtering benchmark from asset calculations
        constituents = standings[standings.index !=self.benchmark]
        # Top (N insert any variable or change n for the amount of leaders)
        top_tickers = constituents.head(top_n).index
        for ticker in top_tickers:
            final_val = float(cum_growth[ticker].iloc[-1] * 100)
            h_line,= ax.plot(cum_growth.index, cum_growth[ticker] * 100, alpha=0.8, lw=2)
            plot_items.append((final_val, h_line, f"{ticker}: {final_val:+.2f}%"))

        #Bottom laggard ( formation requires tail and indexing)
        bottom_ticker = constituents.tail(1).index[0]
        bottom_val = float(cum_growth[bottom_ticker].iloc[-1] * 100)
        h_laggard, = ax.plot(cum_growth.index, cum_growth[bottom_ticker] * 100,
                color='maroon', linestyle='--', lw=2.5)
        plot_items.append((bottom_val, h_laggard, f" {bottom_ticker}: {bottom_val:+.2f}% (Laggard)"))
        
        # Sorting legend items by actual final return values (descending)
        plot_items.sort(key=lambda x: x[0], reverse=True)
        ax.legend([item[1] for item in plot_items], [item[2] for item in plot_items],
                  loc='upper left', frameon=True, facecolor='white', edgecolor='none', fontsize=10)
        

        #formatting fix
        label_positions = []
        for val, _, label in plot_items:
            ticker_name = label.split(':')[0]
            color = 'darkolivegreen' if "Avg" in label else ('maroon' if "Laggard" in label else 'black')
            weight = 'bold' if ("Avg" in label or "Laggard" in label) else 'normal'
            label_positions.append({'y': val, 'text': f' {ticker_name}\n {val:+.2f}%', 'color': color, 'weight': weight})

         # sorting the position array descending before enforcing spacing
        label_positions.sort(key=lambda x: x['y'], reverse=True)
        min_gap = 4.5
        for _ in range(150):
            for i in range(len(label_positions) -1):
                current_gap = label_positions[i]['y'] - label_positions[i+1]['y']
                if current_gap < min_gap:
                    overlap = min_gap - current_gap
                    label_positions[i]['y'] += overlap / 2
                    label_positions[i+1]['y'] -= overlap /2

        # Creating trailing label bubbles inside the chart boundary
        text_x_pos = last_date + pd.Timedelta(days=1)
        for lp in label_positions:
            ax.text(text_x_pos, lp['y'], lp['text'], color=lp['color'], weight=lp['weight'],
                    va='center', ha='left', fontsize=9,
                    bbox=dict(boxstyle='round, pad=0.3', facecolor='#f8f9fa', edgecolor='#e9ecef', alpha=0.9))
            


            

    
        ax.set_title(f"YTD 2026 Sector Analysis: Leaders vs {self.benchmark}", fontsize=14, weight='bold', pad=15)
        ax.set_ylabel("Cumulative Return (%)", fontsize=11, weight='bold')
        ax.grid(True, linestyle=':', alpha=0.6)
        #adding extension of yaxis
        ax.set_xlim(cum_growth.index[0], last_date + pd.Timedelta(days=10))
        plt.tight_layout()
        
    
    def plot_momentum_space(self, standings):
        #Use the momentum scores in a graph
        fig, ax = plt.subplots(figsize=(11,6.5))
        
        x_vol = standings['Risk (Vol %)']
        y_ret = standings['Return (%)']
        scores = standings['Mom Score']
        tickers = standings.index

        #Size and color maps directly to the calculate momentum score
        scatter = ax.scatter(x_vol, y_ret, c=scores, cmap='RdYlGn', s=350,
                              edgecolors='black', linewidths=1.5, alpha=0.9, zorder=3)
        for i, ticker in enumerate(tickers):
            ax.text(x_vol.iloc[i], y_ret.iloc[i], f' {ticker}',
                     fontsize=9, weight='bold', va='center', ha='left', zorder=4)
            
        cbar = fig.colorbar(scatter, ax=ax)
        cbar.set_label('Risk-Adjusted Momentum Score (Return/Risk)', rotation=270, labelpad=20, weight='bold')
        ax.set_title("Risk vs Return Space", fontsize=14, weight='bold', pad=15)
        ax.set_xlabel("Annualized Volatility / Risk (%)", fontsize=11, weight='bold')
        ax.set_ylabel("YTD Cumulative Return (%)", fontsize=11, weight='bold')
        ax.grid(True, linestyle=':', alpha=0.6)
        ax.axhline(0, color='black', lw=1.2, alpha=0.4)
        plt.tight_layout()
        

                              



if __name__== "__main__":
    try:
        with open('weights.json', 'r') as f:
            xle_weights = json.load(f)
        print(f"Loaded {len(xle_weights)} holdings from weight.json")
    except FileNotFoundError:
        print("Error: weights.json not found, adjust the parser file first")
        xle_weights = {}

    if xle_weights:
        # Call the primary sector function with correct inputs
    
        sec_mom = SectorMoM(xle_weights,benchmark="XLE", start_date="2026-01-01")
        #Creating the standings and printing it
        #Print XLE return right above table header for context
        
        ytd_standings = sec_mom.get_ytd_performance()
        print("\n=====================================")
        print(f" Benchmark Context | XLE YTD Return: {sec_mom.xle_ytd_return:+.2f}%")
        print("\n--- YTD Momentum Standings----")
        print(ytd_standings.to_string())

       

        #Desinging the multi-horizon table
        print("\n--- Multiple Time Horizons Momentum Scores ---")
        time_horizons_df = sec_mom.grab_time_horizons()
        print(time_horizons_df.to_string())
        #Exhibit 1: Cumulative performance over time of top 3
        sec_mom.plot_performance(ytd_standings, top_n=3)
        # Exhibit 2: Risk vs Return performance 
        sec_mom.plot_momentum_space(ytd_standings)
        plt.show()
        


