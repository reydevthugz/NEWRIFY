import contextlib
import importlib
import io
import json
import os

import pandas as pd

from app.config.settings import DATASET_PATH, FAKE_CSV, KAGGLE_AVAILABLE, TRUE_CSV

class KaggleDatasetService:
    def __init__(self):
        self.dataset_path = str(DATASET_PATH)
        self.is_downloaded = False
    
    def setup_kaggle_credentials(self, username, key):
        """Setup Kaggle API credentials"""
        if not KAGGLE_AVAILABLE:
            return False, "Kaggle module not installed. Please install with: pip install kaggle"
            
        try:
            kaggle_dir = os.path.expanduser("~/.kaggle")
            os.makedirs(kaggle_dir, exist_ok=True)
            
            credentials = {
                "username": username,
                "key": key
            }
            
            with open(os.path.join(kaggle_dir, "kaggle.json"), "w") as f:
                json.dump(credentials, f)
            
            os.chmod(os.path.join(kaggle_dir, "kaggle.json"), 0o600)
            return True, "Kaggle credentials configured successfully"
        except Exception as e:
            return False, f"Error setting up credentials: {str(e)}"
    
    def _has_kaggle_credentials(self):
        config_file = os.path.expanduser("~/.kaggle/kaggle.json")
        if os.getenv('KAGGLE_USERNAME') and os.getenv('KAGGLE_KEY'):
            return True
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    credentials = json.load(f)
                return bool(credentials.get('username')) and bool(credentials.get('key'))
            except Exception:
                return False
        return False

    def download_dataset(self, progress_callback=None):
        """Download fake news dataset from Kaggle"""
        try:
            if progress_callback:
                progress_callback(10, "Preparing dataset...")
            
            # If Kaggle is not available, create sample dataset
            if not KAGGLE_AVAILABLE or not self._has_kaggle_credentials():
                if progress_callback:
                    progress_callback(30, "Creating sample dataset...")
                return True, self.create_sample_dataset()
            
            # Try to download the dataset with Kaggle only when credentials exist
            try:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    kaggle_module = importlib.import_module('kaggle')
                    KaggleApi = importlib.import_module('kaggle.api.kaggle_api_extended').KaggleApi
                    api = KaggleApi()
                    api.authenticate()
                    api.dataset_download_files(
                        'clmentbisaillon/fake-and-real-news-dataset',
                        path='.',
                        unzip=True
                    )
                if progress_callback:
                    progress_callback(50, "Dataset downloaded, processing...")
            except Exception:
                if progress_callback:
                    progress_callback(30, "Creating sample dataset...")
                return True, self.create_sample_dataset()
            
            # Load and process the dataset
            if progress_callback:
                progress_callback(70, "Loading dataset...")
            
            # Try to load real dataset files
            fake_file = str(FAKE_CSV)
            true_file = str(TRUE_CSV)
            
            if os.path.exists(fake_file) and os.path.exists(true_file):
                fake_df = pd.read_csv(fake_file)
                true_df = pd.read_csv(true_file)
                
                # Add labels
                fake_df['label'] = 1
                true_df['label'] = 0
                
                # Combine datasets
                df = pd.concat([fake_df, true_df], ignore_index=True)
                
                # Use 'text' column if available, otherwise combine title and text
                if 'text' in df.columns:
                    df['content'] = df['text']
                else:
                    df['content'] = df['title'].fillna('') + ' ' + df['text'].fillna('')
                
            else:
                # Use sample dataset
                df = pd.read_csv(self.dataset_path)
            
            if progress_callback:
                progress_callback(90, "Preprocessing data...")
            
            # Clean and preprocess
            df = df.dropna(subset=['content'])
            df['content'] = df['content'].astype(str)
            
            # Save processed dataset
            df[['content', 'label']].to_csv(self.dataset_path, index=False)
            
            if progress_callback:
                progress_callback(100, f"Dataset ready! {len(df)} articles loaded.")
            
            self.is_downloaded = True
            return True, df
            
        except Exception as e:
            if progress_callback:
                progress_callback(0, f"Error: {str(e)}")
            return False, None
    
    def create_sample_dataset(self):
        """Create a comprehensive sample dataset"""
        fake_news_samples = [
            "BREAKING: Scientists discover shocking truth about vaccines that doctors don't want you to know! This will change everything!",
            "EXCLUSIVE: Celebrity spotted doing normal human activities, you won't believe what happens next! Click here for shocking details!",
            "LEAKED: Government documents reveal secret plan to control your mind through 5G towers and chemtrails!",
            "UNBELIEVABLE: This one weird trick will make you rich overnight, banks hate it! Doctors are amazed!",
            "EXPOSED: The truth about organic food that the industry doesn't want you to know! Big pharma conspiracy revealed!",
            "SHOCKING: Local man discovers ancient secret that makes him immortal! Scientists baffled by this discovery!",
            "URGENT: New study proves that drinking water is actually dangerous! What they don't tell you will shock you!",
            "BREAKING: Aliens have been living among us for decades, government finally admits the truth!",
            "EXCLUSIVE: This miracle cure will eliminate all diseases forever! Pharmaceutical companies trying to hide it!",
            "LEAKED: Secret footage shows politicians planning to steal your money through fake climate change agenda!"
        ]
        
        real_news_samples = [
            "The Federal Reserve announced new interest rate policies to combat inflation, raising rates by 0.25 percentage points.",
            "Local university researchers publish peer-reviewed study on climate change impacts in coastal regions.",
            "Stock market closes with mixed results as investors await quarterly earnings reports from major corporations.",
            "New archaeological discovery sheds light on ancient civilization practices in Mediterranean region.",
            "Medical journal publishes comprehensive study on COVID-19 vaccine effectiveness across different age groups.",
            "Economic indicators show steady growth in manufacturing sector, unemployment rates remain stable.",
            "Research team at MIT develops new renewable energy technology that could reduce solar panel costs.",
            "Local government announces infrastructure improvement plans for public transportation system.",
            "International trade negotiations continue as countries work to establish new economic partnerships.",
            "Health officials provide update on seasonal flu vaccination campaign, recommend early immunization."
        ]
        
        # Create expanded dataset
        all_texts = []
        all_labels = []
        
        # Add fake news samples (multiple variations)
        for text in fake_news_samples:
            for i in range(5):  # Create 5 variations of each
                variation = text.replace("BREAKING:", ["URGENT:", "ALERT:", "SHOCKING:", "EXCLUSIVE:", "LEAKED:"][i % 5])
                all_texts.append(variation)
                all_labels.append(1)
        
        # Add real news samples (multiple variations)
        for text in real_news_samples:
            for i in range(5):  # Create 5 variations of each
                all_texts.append(text)
                all_labels.append(0)
        
        # Create DataFrame
        df = pd.DataFrame({
            'content': all_texts,
            'label': all_labels
        })
        
        # Shuffle the dataset
        df = df.sample(frac=1).reset_index(drop=True)
        
        # Save to CSV
        df.to_csv(self.dataset_path, index=False)
        return df


KaggleDatasetManager = KaggleDatasetService
