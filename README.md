# MorphoL2Compounder

## Overview
`MorphoL2Compounder` is a smart contract designed to automate yield compounding strategies on the Base L2 network (Chain ID: 8453). Built on top of an ERC4626 vault standard structure, it automatically harvests, swaps, and reinvests reward tokens back into the underlying asset to maximize yield generation for depositors.

**Source**: This contract is utilized in Yearn V3 on the Base network. You can view the vault details here: [Yearn V3 - Base - 0xF115C134c23C7A05FBD489A8bE3116EbF54B0D9f](https://yearn.fi/v3/8453/0xF115C134c23C7A05FBD489A8bE3116EbF54B0D9f).

## Core Mechanics

1. **Reward Token Harvesting & Swapping**: 
   - The contract holds a registry of supported `allRewardTokens`.
   - When compounding is triggered (`_claimAndSellRewards`), the contract loops through the reward tokens and checks if the balance exceeds the configured `minAmountToSellMapping`.
   - If the balance is sufficient, it swaps the reward tokens for the underlying asset.

2. **Multi-DEX Swapping Integration**:
   - The strategy supports multiple decentralized exchanges on Base to ensure the best routing for selling rewards. The `SwapType` can be configured per token:
     - **Aerodrome**: Uses predefined routes on the Aerodrome Router (`0xcF77a3Ba9A5CA399B7c97c74d54e5b1Beb874E43`).
     - **Uniswap V3**: Uses standard Uniswap V3 pools with configurable fee tiers.
     - **Trade Factory**: Supports Yearn-style Trade Factory integrations.

3. **Automated Reinvestment**:
   - Once the reward tokens are successfully swapped into the primary underlying asset, the contract computes the available limit.
   - It then automatically reinvests (`_deployFunds`) the underlying assets back into the primary yield source (e.g., a Morpho market or vault), compounding the returns.

## Management Features
The contract includes several `onlyManagement` functions to maintain the strategy:
- `addRewardToken` / `removeRewardToken`: Dynamically update the list of reward tokens and their swap types.
- `setMinAmountToSellMapping`: Adjust the minimum threshold for selling a reward token to avoid reverts or high slippage on low liquidity.
- `setRoutes`: Configure the optimal swap path for Aerodrome.
- `setUniFees`: Set the pool fee tier for Uniswap V3 swaps.
- `setSwapType`: Change the DEX used for a specific reward token.
- Trade factory enablement and configuration functions.

## Technical Stack
- **Language**: Solidity `^0.8.18`
- **Inherits**: 
  - `Base4626Compounder`: Base contract for an ERC4626 compounder.
  - `TradeFactorySwapper`: Logic for interacting with Trade Factory.
  - `UniswapV3Swapper`: Logic for interacting with Uniswap V3 routers.
