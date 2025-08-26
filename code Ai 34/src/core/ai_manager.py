"""
SuperAI Manager - Central AI coordination with product search
Manages multiple AI providers and intelligent routing
"""

import asyncio
import aiohttp
import time
import re
from typing import Dict, List, Optional, Any
from urllib.parse import quote_plus

from .types import AIRequest, AIResponse, TaskType, ProductSearchResult, WebSearchResult
from ..providers.ollama_provider import OllamaProvider
from ..utils.youtube_learner import YouTubeLearner


class AIManager:
    """Central AI manager with product search capabilities."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.ollama_config = config.get('ollama', {})

        # Initialize providers
        self.ollama_provider = OllamaProvider(self.ollama_config)

        # Initialize YouTube learner
        self.youtube_learner = YouTubeLearner(config)

        # Product search settings
        self.search_timeout = 8
        
    async def process_request(self, request: AIRequest) -> AIResponse:
        """Process an AI request with intelligent routing."""
        start_time = time.time()

        # Detect if this is a YouTube learning request
        if self._is_youtube_request(request.message):
            return await self._handle_youtube_learning(request, start_time)

        # Detect if this is a web search request (check before product search for crypto/real-time data)
        if self._is_web_search(request.message):
            return await self._handle_web_search(request, start_time)

        # Detect if this is a product search request
        if self._is_product_search(request.message):
            return await self._handle_product_search(request, start_time)

        # Regular AI processing
        return await self._handle_regular_request(request, start_time)
    
    def _is_youtube_request(self, message: str) -> bool:
        """Check if the message contains a YouTube URL or learning request."""
        # Check for YouTube URLs
        if self.youtube_learner.is_youtube_url(message):
            return True

        # Check for YouTube learning keywords
        youtube_keywords = [
            'learn from video', 'youtube video', 'watch video', 'video content',
            'analyze video', 'summarize video', 'video transcript', 'youtube.com',
            'youtu.be', 'video learning', 'extract from video'
        ]
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in youtube_keywords)

    def _is_product_search(self, message: str) -> bool:
        """Check if the message is asking for product search."""
        message_lower = message.lower()

        # Exclude crypto/financial queries
        if any(crypto in message_lower for crypto in ['btc', 'bitcoin', 'ethereum', 'crypto', 'stock', 'exchange rate']):
            return False

        # Check for e-commerce specific keywords
        ecommerce_keywords = [
            'buy', 'purchase', 'shopping', 'flipkart', 'amazon', 'shop',
            'deal', 'offer', 'discount', 'laptop', 'phone', 'mobile',
            'computer', 'electronics', 'headphones', 'tablet'
        ]

        # Only trigger if it's clearly about buying products
        return any(keyword in message_lower for keyword in ecommerce_keywords)
    
    def _is_web_search(self, message: str) -> bool:
        """Check if the message needs web search."""
        search_keywords = [
            'latest', 'current', 'recent', 'news', 'today', 'now',
            'what is happening', 'search for', 'find information',
            'tell me about', 'weather', 'stock price', 'price of',
            'btc', 'bitcoin', 'ethereum', 'crypto', 'cryptocurrency',
            'exchange rate', 'market price', 'live price', 'real time'
        ]
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in search_keywords)

    async def _handle_youtube_learning(self, request: AIRequest, start_time: float) -> AIResponse:
        """Handle YouTube video learning requests."""
        try:
            # Extract YouTube URL from message
            youtube_url = self._extract_youtube_url(request.message)

            if not youtube_url:
                # If no URL found, provide guidance
                ai_prompt = f"User asked: {request.message}\n\nThis seems to be about YouTube video learning, but no valid YouTube URL was found. Explain how to use YouTube learning features and ask for a valid YouTube URL."
                ai_content = await self.ollama_provider.generate(ai_prompt, max_tokens=200)

                response_time = time.time() - start_time
                return AIResponse(
                    content=ai_content,
                    provider="ollama_youtube_guidance",
                    model=self.ollama_config.get('models', {}).get('general', 'tinyllama'),
                    response_time=response_time,
                    session_id=request.session_id
                )

            # Learn from the YouTube video
            learning_result = await self.youtube_learner.learn_from_video(youtube_url)

            if 'error' in learning_result:
                # Handle learning errors
                error_msg = learning_result['error']
                ai_prompt = f"User tried to learn from YouTube video: {youtube_url}\n\nError occurred: {error_msg}\n\nProvide helpful guidance on what went wrong and how to fix it."
                ai_content = await self.ollama_provider.generate(ai_prompt, max_tokens=250)

                response_time = time.time() - start_time
                return AIResponse(
                    content=f"❌ {error_msg}\n\n{ai_content}",
                    provider="ollama_youtube_error",
                    model=self.ollama_config.get('models', {}).get('general', 'tinyllama'),
                    response_time=response_time,
                    session_id=request.session_id
                )

            # Successfully learned from video
            video_info = learning_result.get('video_info', {})
            transcript = learning_result.get('transcript', '')

            # Create intelligent AI prompt based on available content
            ai_prompt = self._create_intelligent_video_prompt(
                youtube_url, video_info, transcript, request.message
            )

            ai_content = await self.ollama_provider.generate(ai_prompt, max_tokens=500)

            # Format the response with video info
            formatted_response = f"📺 **YouTube Video Analysis**\n\n"
            formatted_response += f"🎬 **{video_info.get('title', 'Unknown Video')}**\n"
            formatted_response += f"👤 Creator: {video_info.get('uploader', 'Unknown')}\n"
            formatted_response += f"⏱️ Duration: {video_info.get('duration', 0) // 60}:{video_info.get('duration', 0) % 60:02d}\n"
            formatted_response += f"📊 Word Count: {learning_result.get('word_count', 0)} words\n\n"
            formatted_response += f"🧠 **AI Analysis:**\n{ai_content}\n\n"
            formatted_response += f"🔗 **Video Link:** {youtube_url}"

            response_time = time.time() - start_time

            return AIResponse(
                content=formatted_response,
                provider="ollama_with_youtube_learning",
                model=self.ollama_config.get('models', {}).get('general', 'tinyllama'),
                response_time=response_time,
                session_id=request.session_id
            )

        except Exception as e:
            # Fallback to regular AI
            ai_prompt = f"User asked about YouTube video learning: {request.message}\n\nThere was a technical issue with video processing. Provide general guidance about YouTube learning capabilities and suggest trying again."
            ai_content = await self.ollama_provider.generate(ai_prompt, max_tokens=200)

            response_time = time.time() - start_time
            return AIResponse(
                content=f"⚠️ Technical issue with video processing: {str(e)}\n\n{ai_content}",
                provider="ollama_youtube_fallback",
                model=self.ollama_config.get('models', {}).get('general', 'tinyllama'),
                response_time=response_time,
                session_id=request.session_id
            )

    async def _handle_product_search(self, request: AIRequest, start_time: float) -> AIResponse:
        """Handle product search requests."""
        try:
            # Extract product query
            product_query = self._extract_product_query(request.message)
            
            # Search for products
            products = await self._search_products(product_query)
            
            # Generate AI response with product results
            if products:
                product_info = self._format_product_results(products)
                ai_prompt = f"User is looking for: {product_query}\n\nProduct search results:\n{product_info}\n\nProvide a helpful summary and recommendations."
            else:
                ai_prompt = f"User is looking for: {product_query}\n\nNo specific products found. Provide general advice about this product category."
            
            # Get AI response
            ai_content = await self.ollama_provider.generate(ai_prompt, max_tokens=300)
            
            response_time = time.time() - start_time
            
            return AIResponse(
                content=ai_content,
                provider="ollama_with_product_search",
                model=self.ollama_config.get('models', {}).get('general', 'tinyllama'),
                response_time=response_time,
                session_id=request.session_id
            )
            
        except Exception as e:
            # Fallback to regular AI
            return await self._handle_regular_request(request, start_time)
    
    async def _handle_web_search(self, request: AIRequest, start_time: float) -> AIResponse:
        """Handle web search requests."""
        try:
            # Extract search query
            search_query = self._extract_search_query(request.message)
            
            # Perform web search
            search_results = await self._web_search(search_query)
            
            # Generate AI response with search results
            if search_results:
                search_info = self._format_search_results(search_results)
                ai_prompt = f"""User asked: {request.message}

REAL-TIME WEB SEARCH RESULTS for '{search_query}':
{search_info}

IMPORTANT: Use ONLY the real-time data provided above. Do NOT make up prices, dates, or numbers. If the search results contain current prices or data, use those exact values. If no real data is available, clearly state that current information could not be retrieved.

Provide a comprehensive answer based ONLY on the real information provided above."""
            else:
                ai_prompt = f"""User asked: {request.message}

No current web results found for this query.

IMPORTANT: Since no real-time data was retrieved, clearly state that you cannot provide current information and explain that the user should check reliable financial websites for up-to-date prices or data."""
            
            # Get AI response
            ai_content = await self.ollama_provider.generate(ai_prompt, max_tokens=400)
            
            response_time = time.time() - start_time
            
            return AIResponse(
                content=ai_content,
                provider="ollama_with_web_search",
                model=self.ollama_config.get('models', {}).get('general', 'tinyllama'),
                response_time=response_time,
                session_id=request.session_id
            )
            
        except Exception as e:
            # Fallback to regular AI
            return await self._handle_regular_request(request, start_time)
    
    async def _handle_regular_request(self, request: AIRequest, start_time: float) -> AIResponse:
        """Handle regular AI requests."""
        try:
            ai_content = await self.ollama_provider.generate(
                request.message, 
                max_tokens=request.max_tokens or 300
            )
            
            response_time = time.time() - start_time
            
            return AIResponse(
                content=ai_content,
                provider="ollama",
                model=self.ollama_config.get('models', {}).get('general', 'tinyllama'),
                response_time=response_time,
                session_id=request.session_id
            )
            
        except Exception as e:
            response_time = time.time() - start_time
            return AIResponse(
                content=f"I apologize, but I'm having trouble processing your request right now. Error: {str(e)}",
                provider="error",
                model="none",
                response_time=response_time,
                session_id=request.session_id
            )
    
    def _extract_product_query(self, message: str) -> str:
        """Extract product search query from message."""
        # Simple extraction - remove common words
        stop_words = ['buy', 'purchase', 'find', 'search', 'for', 'me', 'a', 'an', 'the', 'best', 'good', 'cheap']
        words = message.lower().split()
        filtered_words = [word for word in words if word not in stop_words and len(word) > 2]
        return ' '.join(filtered_words[:5])  # Limit to 5 words
    
    def _extract_search_query(self, message: str) -> str:
        """Extract search query from message."""
        # Simple extraction
        stop_words = ['what', 'is', 'tell', 'me', 'about', 'find', 'search', 'for', 'latest', 'current']
        words = message.lower().split()
        filtered_words = [word for word in words if word not in stop_words and len(word) > 2]
        return ' '.join(filtered_words[:6])  # Limit to 6 words

    def _extract_youtube_url(self, message: str) -> Optional[str]:
        """Extract YouTube URL from message."""
        import re

        # YouTube URL patterns
        patterns = [
            r'https?://(?:www\.)?youtube\.com/watch\?v=[a-zA-Z0-9_-]+',
            r'https?://(?:www\.)?youtu\.be/[a-zA-Z0-9_-]+',
            r'https?://(?:www\.)?youtube\.com/embed/[a-zA-Z0-9_-]+',
            r'https?://(?:www\.)?youtube\.com/v/[a-zA-Z0-9_-]+'
        ]

        for pattern in patterns:
            match = re.search(pattern, message)
            if match:
                return match.group(0)

        return None

    def _create_intelligent_video_prompt(self, youtube_url: str, video_info: Dict[str, Any],
                                       transcript: str, user_request: str) -> str:
        """Create an intelligent AI prompt based on available video content."""

        title = video_info.get('title', 'Unknown Video')
        creator = video_info.get('uploader', 'Unknown')
        duration = video_info.get('duration', 0)
        views = video_info.get('view_count', 0)
        description = video_info.get('description', '')

        # Determine content analysis approach based on what's available
        if transcript and len(transcript) > 100:
            # Full transcript available - comprehensive analysis
            prompt = f"""User wants to learn from YouTube video: {youtube_url}

VIDEO DETAILS:
- Title: {title}
- Creator: {creator}
- Duration: {duration // 60}:{duration % 60:02d}
- Views: {views:,} views

FULL TRANSCRIPT CONTENT:
{transcript[:3000]}{'...' if len(transcript) > 3000 else ''}

USER REQUEST: {user_request}

ANALYSIS TASK:
Provide a comprehensive analysis of this video including:
1. Main topic and key concepts covered
2. Important insights and takeaways
3. Step-by-step breakdown if it's a tutorial
4. Key quotes or important statements
5. Practical applications of the content
6. Answer any specific questions from the user's request

Be detailed and educational in your response."""

        elif transcript and len(transcript) > 20:
            # Limited transcript - focused analysis
            prompt = f"""User wants to learn from YouTube video: {youtube_url}

VIDEO DETAILS:
- Title: {title}
- Creator: {creator}
- Duration: {duration // 60}:{duration % 60:02d}

AVAILABLE CONTENT:
{transcript}

USER REQUEST: {user_request}

ANALYSIS TASK:
Based on the available content, provide:
1. Main topic and purpose of the video
2. Key insights from the available information
3. Educational value and takeaways
4. Answer the user's specific questions
5. Suggest what additional learning might be valuable

Provide a thoughtful analysis based on the available information."""

        else:
            # No transcript - intelligent inference from metadata
            prompt = f"""User wants to learn from YouTube video: {youtube_url}

VIDEO DETAILS:
- Title: {title}
- Creator: {creator}
- Duration: {duration // 60}:{duration % 60:02d}
- Views: {views:,} views

DESCRIPTION:
{description[:1000] if description else 'No description available'}

USER REQUEST: {user_request}

INTELLIGENT ANALYSIS TASK:
Even without a transcript, provide valuable insights by:

1. TOPIC ANALYSIS: Analyze the title to understand the main subject
2. CONTENT PREDICTION: Based on the title, creator, and description, predict what this video likely covers
3. EDUCATIONAL VALUE: Explain what someone could learn from a video on this topic
4. LEARNING GUIDANCE: Provide key concepts and areas to focus on for this subject
5. RELATED KNOWLEDGE: Share relevant information about the topic that would complement watching this video
6. ACTIONABLE INSIGHTS: Give practical advice related to the video's apparent topic

Be comprehensive and educational, using your knowledge to provide value even without the full video content.

EXAMPLE APPROACH:
- If it's a programming tutorial, explain key programming concepts
- If it's a cooking video, provide cooking tips and techniques
- If it's educational content, break down the subject matter
- If it's a review, explain what to look for in such products/services

Make your response as helpful as if you had watched the video yourself."""

        return prompt

    async def _search_products(self, query: str) -> List[ProductSearchResult]:
        """Search for products on e-commerce sites."""
        products = []

        try:
            # Search Flipkart
            flipkart_results = await self._search_flipkart(query)
            products.extend(flipkart_results)

            # Search Amazon (basic)
            amazon_results = await self._search_amazon(query)
            products.extend(amazon_results)

        except Exception as e:
            print(f"Product search error: {e}")

        return products[:5]  # Limit to 5 results

    async def _search_flipkart(self, query: str) -> List[ProductSearchResult]:
        """Search Flipkart for products."""
        try:
            search_url = f"https://www.flipkart.com/search?q={quote_plus(query)}"

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.search_timeout)) as session:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }

                async with session.get(search_url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self._parse_flipkart_results(html)

        except Exception as e:
            print(f"Flipkart search error: {e}")

        return []

    async def _search_amazon(self, query: str) -> List[ProductSearchResult]:
        """Search Amazon for products."""
        try:
            search_url = f"https://www.amazon.in/s?k={quote_plus(query)}"

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.search_timeout)) as session:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }

                async with session.get(search_url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self._parse_amazon_results(html)

        except Exception as e:
            print(f"Amazon search error: {e}")

        return []

    def _parse_flipkart_results(self, html: str) -> List[ProductSearchResult]:
        """Parse Flipkart search results."""
        products = []

        # Simple regex-based parsing (basic implementation)
        try:
            # This is a simplified parser - in production, use BeautifulSoup
            title_pattern = r'title="([^"]+)"'
            price_pattern = r'₹([\d,]+)'

            titles = re.findall(title_pattern, html)
            prices = re.findall(price_pattern, html)

            for i, title in enumerate(titles[:3]):
                price = f"₹{prices[i]}" if i < len(prices) else "Price not available"

                products.append(ProductSearchResult(
                    title=title[:100],  # Limit title length
                    price=price,
                    url=f"https://www.flipkart.com/search?q={quote_plus(title)}",
                    source="flipkart"
                ))

        except Exception as e:
            print(f"Flipkart parsing error: {e}")

        return products

    def _parse_amazon_results(self, html: str) -> List[ProductSearchResult]:
        """Parse Amazon search results."""
        products = []

        # Simple regex-based parsing (basic implementation)
        try:
            title_pattern = r'data-cy="title-recipe">([^<]+)'
            price_pattern = r'₹([\d,]+)'

            titles = re.findall(title_pattern, html)
            prices = re.findall(price_pattern, html)

            for i, title in enumerate(titles[:2]):
                price = f"₹{prices[i]}" if i < len(prices) else "Price not available"

                products.append(ProductSearchResult(
                    title=title.strip()[:100],
                    price=price,
                    url=f"https://www.amazon.in/s?k={quote_plus(title)}",
                    source="amazon"
                ))

        except Exception as e:
            print(f"Amazon parsing error: {e}")

        return products

    async def _web_search(self, query: str) -> List[WebSearchResult]:
        """Perform web search with special handling for crypto prices."""
        try:
            # Check if this is a cryptocurrency price query
            if self._is_crypto_query(query):
                crypto_results = await self._get_crypto_price(query)
                if crypto_results:
                    return crypto_results

            # Use DuckDuckGo for general web search
            search_url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.search_timeout)) as session:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }

                async with session.get(search_url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self._parse_web_results(html)

        except Exception as e:
            print(f"Web search error: {e}")

        return []

    def _is_crypto_query(self, query: str) -> bool:
        """Check if query is asking for cryptocurrency prices."""
        crypto_keywords = ['btc', 'bitcoin', 'ethereum', 'eth', 'crypto', 'cryptocurrency', 'price']
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in crypto_keywords)

    async def _get_crypto_price(self, query: str) -> List[WebSearchResult]:
        """Get real-time cryptocurrency prices."""
        try:
            # Determine which crypto
            query_lower = query.lower()
            if 'btc' in query_lower or 'bitcoin' in query_lower:
                crypto_symbol = 'bitcoin'
            elif 'eth' in query_lower or 'ethereum' in query_lower:
                crypto_symbol = 'ethereum'
            else:
                crypto_symbol = 'bitcoin'  # Default

            # Try CoinGecko API (free, no API key needed)
            api_url = f"https://api.coingecko.com/api/v3/simple/price?ids={crypto_symbol}&vs_currencies=usd&include_24hr_change=true"

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
                async with session.get(api_url) as response:
                    if response.status == 200:
                        data = await response.json()

                        if crypto_symbol in data:
                            price_data = data[crypto_symbol]
                            price = price_data.get('usd', 0)
                            change_24h = price_data.get('usd_24h_change', 0)

                            # Format the result
                            change_symbol = "+" if change_24h >= 0 else ""
                            result_text = f"Current {crypto_symbol.title()} Price: ${price:,.2f} ({change_symbol}{change_24h:.2f}% 24h)"

                            return [WebSearchResult(
                                title=f"{crypto_symbol.title()} Live Price",
                                snippet=result_text,
                                url=f"https://www.coingecko.com/en/coins/{crypto_symbol}",
                                source="coingecko_api"
                            )]

            # Fallback: Try scraping CoinMarketCap
            return await self._scrape_crypto_price(crypto_symbol)

        except Exception as e:
            print(f"Crypto price fetch error: {e}")
            return []

    async def _scrape_crypto_price(self, crypto_symbol: str) -> List[WebSearchResult]:
        """Fallback: Scrape crypto price from CoinMarketCap."""
        try:
            if crypto_symbol == 'bitcoin':
                url = "https://coinmarketcap.com/currencies/bitcoin/"
            elif crypto_symbol == 'ethereum':
                url = "https://coinmarketcap.com/currencies/ethereum/"
            else:
                url = "https://coinmarketcap.com/currencies/bitcoin/"

            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }

                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()

                        # Extract price using regex
                        import re
                        price_pattern = r'\$([0-9,]+\.?[0-9]*)'
                        price_matches = re.findall(price_pattern, html)

                        if price_matches:
                            # Get the first substantial price (usually the main price)
                            for price_str in price_matches:
                                if ',' in price_str or len(price_str) > 4:  # Substantial price
                                    result_text = f"Current {crypto_symbol.title()} Price: ${price_str} (from CoinMarketCap)"

                                    return [WebSearchResult(
                                        title=f"{crypto_symbol.title()} Live Price",
                                        snippet=result_text,
                                        url=url,
                                        source="coinmarketcap_scrape"
                                    )]

        except Exception as e:
            print(f"Crypto scraping error: {e}")

        return []

    def _parse_web_results(self, html: str) -> List[WebSearchResult]:
        """Parse web search results."""
        results = []

        try:
            # Simple parsing for DuckDuckGo results
            title_pattern = r'class="result__title"><a[^>]*>([^<]+)</a>'
            snippet_pattern = r'class="result__snippet">([^<]+)'
            url_pattern = r'class="result__url"[^>]*>([^<]+)'

            titles = re.findall(title_pattern, html)
            snippets = re.findall(snippet_pattern, html)
            urls = re.findall(url_pattern, html)

            for i in range(min(3, len(titles))):
                title = titles[i] if i < len(titles) else "No title"
                snippet = snippets[i] if i < len(snippets) else "No description"
                url = urls[i] if i < len(urls) else "#"

                results.append(WebSearchResult(
                    title=title.strip()[:100],
                    snippet=snippet.strip()[:200],
                    url=url.strip(),
                    source="web"
                ))

        except Exception as e:
            print(f"Web results parsing error: {e}")

        return results

    def _format_product_results(self, products: List[ProductSearchResult]) -> str:
        """Format product results for AI processing."""
        if not products:
            return "No products found."

        formatted = "Product Search Results:\n"
        for i, product in enumerate(products, 1):
            formatted += f"{i}. {product.title}\n"
            formatted += f"   Price: {product.price}\n"
            formatted += f"   Source: {product.source.title()}\n"
            formatted += f"   Link: {product.url}\n\n"

        return formatted

    def _format_search_results(self, results: List[WebSearchResult]) -> str:
        """Format web search results for AI processing."""
        if not results:
            return "No web results found."

        formatted = "Web Search Results:\n"
        for i, result in enumerate(results, 1):
            formatted += f"{i}. {result.title}\n"
            formatted += f"   {result.snippet}\n"
            formatted += f"   URL: {result.url}\n\n"

        return formatted

    async def test_ollama(self) -> bool:
        """Test Ollama connection."""
        return await self.ollama_provider.is_available()

    async def list_models(self) -> List[str]:
        """List available models."""
        return await self.ollama_provider.list_models()
