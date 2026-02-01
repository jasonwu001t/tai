"""
Tests for tai.fundamental module - Fundamental data providers.

Tests for SEC provider.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from datetime import datetime


class TestFundamentalProviderABC:
    """Tests for FundamentalProvider abstract base class."""
    
    def test_fundamental_provider_import(self):
        """Test FundamentalProvider can be imported."""
        from tai.fundamental.abc import FundamentalProvider
        
        assert FundamentalProvider is not None
    
    def test_fundamental_provider_is_abstract(self):
        """Test that FundamentalProvider cannot be instantiated directly."""
        from tai.fundamental.abc import FundamentalProvider
        
        with pytest.raises(TypeError):
            FundamentalProvider()
    
    def test_fundamental_provider_implementation(self, mock_fundamentals_data, mock_filings_data):
        """Test that FundamentalProvider can be subclassed."""
        from tai.fundamental.abc import FundamentalProvider
        
        class TestFundamental(FundamentalProvider):
            @property
            def name(self) -> str:
                return 'test_fundamental'
            
            def is_authenticated(self) -> bool:
                return True
            
            def get_fundamentals(self, symbol):
                return mock_fundamentals_data
            
            def get_filings(self, symbol, filing_type=None):
                return mock_filings_data
        
        provider = TestFundamental()
        
        assert provider.name == 'test_fundamental'
        
        fundamentals = provider.get_fundamentals('AAPL')
        assert fundamentals['symbol'] == 'AAPL'
        
        filings = provider.get_filings('AAPL')
        assert len(filings) == 3
    
    def test_fundamental_provider_get_financial_statements_default(self, mock_fundamentals_data):
        """Test FundamentalProvider get_financial_statements raises NotImplementedError."""
        from tai.fundamental.abc import FundamentalProvider
        
        class MinimalFundamental(FundamentalProvider):
            @property
            def name(self):
                return 'minimal'
            
            def is_authenticated(self):
                return True
            
            def get_fundamentals(self, symbol):
                return mock_fundamentals_data
            
            def get_filings(self, symbol, filing_type=None):
                return []
        
        provider = MinimalFundamental()
        
        with pytest.raises(NotImplementedError):
            provider.get_financial_statements('AAPL')


class TestSECProvider:
    """Tests for SEC fundamental data provider."""
    
    def test_sec_import(self):
        """Test SEC can be imported."""
        from tai.fundamental.sec import SEC
        
        assert SEC is not None
    
    def test_sec_name(self):
        """Test SEC name property."""
        from tai.fundamental.sec import SEC
        
        sec = SEC()
        assert sec.name == 'sec'
    
    def test_sec_inherits_fundamental_provider(self):
        """Test SEC inherits from FundamentalProvider."""
        from tai.fundamental.sec import SEC
        from tai.fundamental.abc import FundamentalProvider
        
        assert issubclass(SEC, FundamentalProvider)
    
    def test_sec_metrics(self):
        """Test SEC has predefined metrics."""
        from tai.fundamental.sec import SEC
        
        assert 'revenue' in SEC.METRICS
        assert 'net_income' in SEC.METRICS
        assert 'eps_basic' in SEC.METRICS
        assert 'total_assets' in SEC.METRICS
    
    def test_sec_init_default(self):
        """Test SEC initialization with defaults."""
        from tai.fundamental.sec import SEC
        
        sec = SEC()
        
        assert sec._cache is not None
        assert sec._session is not None
    
    def test_sec_init_custom(self):
        """Test SEC initialization with custom params."""
        from tai.fundamental.sec import SEC
        
        sec = SEC(
            user_agent='TestAgent/1.0',
            enable_cache=False,
            cache_ttl=7200
        )
        
        assert sec._cache is None
        assert 'TestAgent' in sec._user_agent
    
    def test_sec_is_authenticated(self):
        """Test SEC is_authenticated method."""
        from tai.fundamental.sec import SEC
        
        sec = SEC()
        
        # SEC is authenticated if user_agent is set
        assert sec.is_authenticated() is True
    
    @patch('tai.fundamental.sec.SEC._get_cik')
    @patch('requests.Session.get')
    def test_sec_get_fundamentals(self, mock_get, mock_get_cik, mock_fundamentals_data):
        """Test SEC get_fundamentals method."""
        from tai.fundamental.sec import SEC
        
        mock_get_cik.return_value = '0000320193'
        
        # Mock SEC API response
        mock_response = Mock()
        mock_response.json.return_value = {
            'entityName': 'Apple Inc.',
            'facts': {
                'us-gaap': {
                    'Revenues': {
                        'units': {
                            'USD': [{'val': 394328000000, 'end': '2023-09-30'}]
                        }
                    }
                }
            }
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        sec = SEC(enable_cache=False)
        result = sec.get_fundamentals('AAPL')
        
        assert result['symbol'] == 'AAPL'
        assert result['cik'] == '0000320193'
    
    @patch('tai.fundamental.sec.SEC._get_cik')
    @patch('requests.Session.get')
    def test_sec_get_filings(self, mock_get, mock_get_cik, mock_filings_data):
        """Test SEC get_filings method."""
        from tai.fundamental.sec import SEC
        
        mock_get_cik.return_value = '0000320193'
        
        # Mock SEC submissions response
        mock_response = Mock()
        mock_response.json.return_value = {
            'filings': {
                'recent': {
                    'form': ['10-K', '10-Q', '8-K'],
                    'filingDate': ['2023-11-03', '2023-08-04', '2023-10-30'],
                    'accessionNumber': ['0000320193-23-000106', '0000320193-23-000077', '0000320193-23-000100'],
                    'primaryDocument': ['aapl-20230930.htm', 'aapl-20230701.htm', 'aapl-20231030.htm'],
                }
            }
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        sec = SEC(enable_cache=False)
        result = sec.get_filings('AAPL')
        
        assert len(result) == 3
        assert result[0]['filing_type'] == '10-K'
    
    @patch('tai.fundamental.sec.SEC._get_cik')
    @patch('requests.Session.get')
    def test_sec_get_filings_filtered(self, mock_get, mock_get_cik):
        """Test SEC get_filings with filing_type filter."""
        from tai.fundamental.sec import SEC
        
        mock_get_cik.return_value = '0000320193'
        
        mock_response = Mock()
        mock_response.json.return_value = {
            'filings': {
                'recent': {
                    'form': ['10-K', '10-Q', '8-K', '10-K'],
                    'filingDate': ['2023-11-03', '2023-08-04', '2023-10-30', '2022-10-28'],
                    'accessionNumber': ['001', '002', '003', '004'],
                    'primaryDocument': ['doc1.htm', 'doc2.htm', 'doc3.htm', 'doc4.htm'],
                }
            }
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        sec = SEC(enable_cache=False)
        result = sec.get_filings('AAPL', filing_type='10-K')
        
        assert len(result) == 2
        assert all(f['filing_type'] == '10-K' for f in result)
    
    def test_sec_caching(self):
        """Test SEC caching functionality."""
        from tai.fundamental.sec import SEC
        
        sec = SEC(enable_cache=True, cache_ttl=3600)
        
        # Manually set cache
        sec._cache.set('fundamentals_AAPL', {'symbol': 'AAPL', 'cached': True})
        
        # Check cache hit
        cached = sec._cache.get('fundamentals_AAPL')
        assert cached is not None
        assert cached['cached'] is True
    
    @patch('requests.Session.get')
    def test_sec_rate_limiting(self, mock_get):
        """Test SEC respects rate limiting."""
        from tai.fundamental.sec import SEC
        import time
        
        mock_response = Mock()
        mock_response.text = 'aapl\t320193'
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        sec = SEC(enable_cache=False)
        
        # Make multiple calls
        start = time.time()
        for _ in range(3):
            try:
                sec._get_cik('AAPL')
            except Exception:
                pass
        elapsed = time.time() - start
        
        # Rate limiter should add some delay
        # With 10 calls/sec, 3 calls should take at least ~0.2s
        assert elapsed >= 0.1


class TestFundamentalModuleExports:
    """Tests for fundamental module exports."""
    
    def test_fundamental_module_exports_provider(self):
        """Test fundamental module exports FundamentalProvider."""
        from tai.fundamental import FundamentalProvider
        
        assert FundamentalProvider is not None
    
    def test_fundamental_module_exports_sec(self):
        """Test fundamental module exports SEC."""
        from tai.fundamental import SEC
        
        assert SEC is not None


class TestSECIntegration:
    """Integration tests for SEC provider.
    
    These tests make real API calls to SEC EDGAR.
    They don't require credentials but do require network access.
    """
    
    @pytest.mark.slow
    def test_sec_real_get_cik(self):
        """Test getting real CIK for a ticker."""
        from tai.fundamental.sec import SEC
        
        sec = SEC()
        cik = sec._get_cik('AAPL')
        
        assert cik is not None
        assert len(cik) == 10  # CIK is zero-padded to 10 digits
    
    @pytest.mark.slow
    def test_sec_real_get_fundamentals(self):
        """Test getting real fundamentals from SEC."""
        from tai.fundamental.sec import SEC
        
        sec = SEC()
        fundamentals = sec.get_fundamentals('AAPL')
        
        assert 'symbol' in fundamentals
        assert 'cik' in fundamentals
        assert 'entity_name' in fundamentals
        assert fundamentals['symbol'] == 'AAPL'
    
    @pytest.mark.slow
    def test_sec_real_get_filings(self):
        """Test getting real filings from SEC."""
        from tai.fundamental.sec import SEC
        
        sec = SEC()
        filings = sec.get_filings('AAPL')
        
        assert isinstance(filings, list)
        assert len(filings) > 0
        
        # Check first filing has required fields
        assert 'filing_type' in filings[0]
        assert 'filing_date' in filings[0]
    
    @pytest.mark.slow
    def test_sec_real_get_filings_10k(self):
        """Test getting real 10-K filings from SEC."""
        from tai.fundamental.sec import SEC
        
        sec = SEC()
        filings = sec.get_filings('AAPL', filing_type='10-K')
        
        assert isinstance(filings, list)
        assert len(filings) > 0
        assert all(f['filing_type'] == '10-K' for f in filings)
