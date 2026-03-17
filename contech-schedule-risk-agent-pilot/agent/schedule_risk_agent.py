import os
import pandas as pd
import networkx as nx
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import streamlit as st

class ScheduleRiskAgent:
    def __init__(self, schedule_path: str = None, risks_path: str = None):
        self.schedule_path = schedule_path or "data/raw/schedule.csv"
        self.risks_path = risks_path or "data/raw/risks.csv"
        self.schedule_df = None
        self.risks_df = None
        self.graph = None
        self.critical_path = None
        
        self.load_data()
        if self.schedule_df is not None:
            self.build_network()
            self.calculate_critical_path()
    
    def load_data(self):
        """Load schedule and risks data from CSV files."""
        try:
            if os.path.exists(self.schedule_path):
                self.schedule_df = pd.read_csv(self.schedule_path)
                # Convert date columns
                self.schedule_df['Start Date'] = pd.to_datetime(self.schedule_df['Start Date'])
                self.schedule_df['End Date'] = pd.to_datetime(self.schedule_df['End Date'])
                st.success(f"Loaded schedule with {len(self.schedule_df)} tasks")
            else:
                st.warning(f"Schedule file not found: {self.schedule_path}")
                
            if os.path.exists(self.risks_path):
                self.risks_df = pd.read_csv(self.risks_path)
                st.success(f"Loaded risks with {len(self.risks_df)} risks")
            else:
                st.warning(f"Risks file not found: {self.risks_path}")
                
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
    
    def build_network(self):
        """Build network graph for critical path analysis."""
        if self.schedule_df is None:
            return
            
        self.graph = nx.DiGraph()
        
        # Add nodes (tasks)
        for _, task in self.schedule_df.iterrows():
            self.graph.add_node(
                task['Task ID'],
                duration=task['Duration (days)'],
                name=task['Task Name'],
                start=task['Start Date'],
                end=task['End Date']
            )
        
        # Add edges (dependencies)
        for _, task in self.schedule_df.iterrows():
            predecessors = str(task['Predecessors']).split(',') if pd.notna(task['Predecessors']) else []
            for pred in predecessors:
                pred = pred.strip()
                if pred and pred.isdigit():
                    self.graph.add_edge(int(pred), task['Task ID'])
    
    def calculate_critical_path(self):
        """Calculate the critical path using CPM."""
        if self.graph is None or len(self.graph.nodes) == 0:
            return []
            
        try:
            # Forward pass - earliest start times
            for node in nx.topological_sort(self.graph):
                pred_times = [self.graph.nodes[pred]['end_time'] for pred in self.graph.predecessors(node) if 'end_time' in self.graph.nodes[pred]]
                earliest_start = max(pred_times) if pred_times else 0
                duration = self.graph.nodes[node]['duration']
                self.graph.nodes[node]['start_time'] = earliest_start
                self.graph.nodes[node]['end_time'] = earliest_start + duration
            
            # Backward pass - latest start times
            nodes_reverse = list(reversed(list(nx.topological_sort(self.graph))))
            project_end = max([self.graph.nodes[node]['end_time'] for node in self.graph.nodes])
            
            for node in nodes_reverse:
                succ_times = [self.graph.nodes[succ]['start_time'] for succ in self.graph.successors(node) if 'start_time' in self.graph.nodes[succ]]
                latest_end = min(succ_times) if succ_times else project_end
                duration = self.graph.nodes[node]['duration']
                self.graph.nodes[node]['end_time_latest'] = latest_end
                self.graph.nodes[node]['start_time_latest'] = latest_end - duration
            
            # Critical path - tasks with zero slack
            self.critical_path = [
                node for node in self.graph.nodes 
                if self.graph.nodes[node]['start_time'] == self.graph.nodes[node]['start_time_latest']
            ]
            
            return self.critical_path
            
        except Exception as e:
            st.error(f"Error calculating critical path: {str(e)}")
            return []
    
    def get_schedule_summary(self) -> str:
        """Get a summary of the project schedule."""
        if self.schedule_df is None:
            return "No schedule data loaded."
            
        total_tasks = len(self.schedule_df)
        completed_tasks = len(self.schedule_df[self.schedule_df['Status'] == 'Completed'])
        in_progress = len(self.schedule_df[self.schedule_df['Status'] == 'In Progress'])
        
        start_date = self.schedule_df['Start Date'].min()
        end_date = self.schedule_df['End Date'].max()
        total_duration = (end_date - start_date).days
        
        return f"""
Project Summary:
- Total Tasks: {total_tasks}
- Completed: {completed_tasks}
- In Progress: {in_progress}
- Planned: {total_tasks - completed_tasks - in_progress}
- Project Duration: {total_duration} days
- Start Date: {start_date.strftime('%Y-%m-%d')}
- End Date: {end_date.strftime('%Y-%m-%d')}
"""
    
    def get_critical_path_info(self) -> str:
        """Get information about the critical path."""
        if self.critical_path is None:
            return "Critical path not calculated."
            
        if not self.critical_path:
            return "No critical path found."
            
        path_tasks = []
        total_duration = 0
        
        for task_id in self.critical_path:
            task = self.schedule_df[self.schedule_df['Task ID'] == task_id].iloc[0]
            path_tasks.append(f"{task['Task Name']} ({task['Duration (days)']} days)")
            total_duration += task['Duration (days)']
        
        return f"""
Critical Path:
- Tasks: {' → '.join(path_tasks)}
- Total Duration: {total_duration} days
- Any delay in these tasks will delay the entire project
"""
    
    def analyze_risks(self) -> str:
        """Analyze project risks."""
        if self.risks_df is None:
            return "No risk data loaded."
            
        high_risk = self.risks_df[
            (self.risks_df['Probability (0-1)'] > 0.3) & 
            (self.risks_df['Impact (days)'] > 5)
        ]
        
        total_risk_impact = (self.risks_df['Probability (0-1)'] * self.risks_df['Impact (days)']).sum()
        
        risk_summary = f"""
Risk Analysis:
- Total Risks: {len(self.risks_df)}
- High Priority Risks: {len(high_risk)}
- Expected Total Delay from Risks: {total_risk_impact:.1f} days

Top Risks:
"""
        
        for _, risk in self.risks_df.nlargest(3, 'Probability (0-1)').iterrows():
            risk_summary += f"- {risk['Risk Description']} (Prob: {risk['Probability (0-1)']:.1%}, Impact: {risk['Impact (days)']} days)\n"
        
        return risk_summary
    
    def answer_query(self, query: str) -> str:
        """Answer user queries about the project."""
        query_lower = query.lower()
        
        if 'critical path' in query_lower:
            return self.get_critical_path_info()
        elif 'schedule' in query_lower or 'summary' in query_lower:
            return self.get_schedule_summary()
        elif 'risk' in query_lower:
            return self.analyze_risks()
        elif 'delay' in query_lower:
            return f"""
Potential Delays:
{self.analyze_risks()}

Critical Path Impact:
{self.get_critical_path_info()}
"""
        else:
            return f"I can help you with information about the project schedule, critical path, risks, and potential delays. Please ask about one of these topics!"