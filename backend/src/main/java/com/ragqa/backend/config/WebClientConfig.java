package com.ragqa.backend.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.reactive.ReactorClientHttpConnector;
import org.springframework.web.reactive.function.client.ExchangeStrategies;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.netty.http.client.HttpClient;

import java.time.Duration;

@Configuration
public class WebClientConfig {

    @Bean
    public WebClient inferenceWebClient(
        @Value("${inference.service.url}") String baseUrl
    ) {
        // Generous timeout: ingestion (clone + parse + embed a large repo) can
        // run several minutes; LLM calls via OpenRouter take 5-30s.
        HttpClient httpClient = HttpClient.create()
            .responseTimeout(Duration.ofMinutes(5));

        // Default 256KB buffer is too small for query responses that may include
        // multiple long code snippets — raise to 10MB.
        ExchangeStrategies strategies = ExchangeStrategies.builder()
            .codecs(c -> c.defaultCodecs().maxInMemorySize(10 * 1024 * 1024))
            .build();

        return WebClient.builder()
            .baseUrl(baseUrl)
            .clientConnector(new ReactorClientHttpConnector(httpClient))
            .exchangeStrategies(strategies)
            .build();
    }
}