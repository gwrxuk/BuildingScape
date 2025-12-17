"""
Variational Autoencoder for Urban Landscape Generation

This module implements a VAE architecture for generating urban landscape
configurations. The model learns a latent representation of landscape
patterns and can generate novel, diverse designs.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
from typing import Tuple, Dict, Any, Optional, List


class LandscapeEncoder(nn.Module):
    """
    Encoder network for landscape patterns
    
    Encodes spatial landscape representations into a latent space
    that captures key design features like green distribution,
    connectivity, and spatial organization.
    """
    
    def __init__(
        self,
        input_dim: int = 64,
        hidden_dims: List[int] = [256, 128],
        latent_dim: int = 32
    ):
        super().__init__()
        
        self.input_dim = input_dim
        self.latent_dim = latent_dim
        
        # Build encoder layers
        layers = []
        in_features = input_dim * input_dim  # Flattened spatial input
        
        for h_dim in hidden_dims:
            layers.extend([
                nn.Linear(in_features, h_dim),
                nn.BatchNorm1d(h_dim),
                nn.LeakyReLU(0.2),
                nn.Dropout(0.2)
            ])
            in_features = h_dim
        
        self.encoder = nn.Sequential(*layers)
        
        # Latent space parameters
        self.fc_mu = nn.Linear(hidden_dims[-1], latent_dim)
        self.fc_logvar = nn.Linear(hidden_dims[-1], latent_dim)
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Encode input to latent distribution parameters
        
        Args:
            x: Input tensor of shape (batch_size, input_dim, input_dim)
        
        Returns:
            mu: Mean of latent distribution
            logvar: Log variance of latent distribution
        """
        batch_size = x.size(0)
        x = x.view(batch_size, -1)  # Flatten spatial dimensions
        
        h = self.encoder(x)
        mu = self.fc_mu(h)
        logvar = self.fc_logvar(h)
        
        return mu, logvar


class LandscapeDecoder(nn.Module):
    """
    Decoder network for landscape generation
    
    Decodes latent vectors back into spatial landscape representations.
    """
    
    def __init__(
        self,
        latent_dim: int = 32,
        hidden_dims: List[int] = [128, 256],
        output_dim: int = 64
    ):
        super().__init__()
        
        self.latent_dim = latent_dim
        self.output_dim = output_dim
        
        # Build decoder layers
        layers = []
        in_features = latent_dim
        
        for h_dim in hidden_dims:
            layers.extend([
                nn.Linear(in_features, h_dim),
                nn.BatchNorm1d(h_dim),
                nn.LeakyReLU(0.2),
                nn.Dropout(0.2)
            ])
            in_features = h_dim
        
        layers.append(nn.Linear(hidden_dims[-1], output_dim * output_dim))
        
        self.decoder = nn.Sequential(*layers)
    
    def forward(self, z: torch.Tensor) -> torch.Tensor:
        """
        Decode latent vector to landscape representation
        
        Args:
            z: Latent vector of shape (batch_size, latent_dim)
        
        Returns:
            Reconstructed landscape of shape (batch_size, output_dim, output_dim)
        """
        batch_size = z.size(0)
        h = self.decoder(z)
        output = h.view(batch_size, self.output_dim, self.output_dim)
        return torch.sigmoid(output)  # Normalize to [0, 1]


class LandscapeVAE(nn.Module):
    """
    Variational Autoencoder for Urban Landscape Generation
    
    A generative model that learns to encode and decode urban landscape
    patterns. The model can:
    - Generate new landscape configurations
    - Interpolate between existing designs
    - Optimize designs in latent space
    
    Architecture:
        Input -> Encoder -> μ, σ -> Sampling -> z -> Decoder -> Output
    
    Attributes:
        encoder: Encoder network
        decoder: Decoder network
        latent_dim: Dimension of latent space
    """
    
    def __init__(
        self,
        input_dim: int = 64,
        latent_dim: int = 32,
        hidden_dims: Optional[List[int]] = None
    ):
        super().__init__()
        
        if hidden_dims is None:
            hidden_dims = [256, 128]
        
        self.input_dim = input_dim
        self.latent_dim = latent_dim
        
        self.encoder = LandscapeEncoder(input_dim, hidden_dims, latent_dim)
        self.decoder = LandscapeDecoder(latent_dim, hidden_dims[::-1], input_dim)
    
    def reparameterize(self, mu: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
        """
        Reparameterization trick for VAE training
        
        Samples from N(mu, sigma) using z = mu + sigma * epsilon
        where epsilon ~ N(0, 1)
        """
        std = torch.exp(0.5 * logvar)
        eps = torch.randn_like(std)
        return mu + eps * std
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        Forward pass through VAE
        
        Args:
            x: Input landscape tensor
        
        Returns:
            reconstruction: Reconstructed landscape
            mu: Latent mean
            logvar: Latent log variance
        """
        mu, logvar = self.encoder(x)
        z = self.reparameterize(mu, logvar)
        reconstruction = self.decoder(z)
        return reconstruction, mu, logvar
    
    def generate(self, num_samples: int = 1) -> torch.Tensor:
        """
        Generate new landscape designs
        
        Samples from the prior distribution p(z) = N(0, I) and
        decodes to landscape space.
        
        Args:
            num_samples: Number of designs to generate
        
        Returns:
            Generated landscape tensors
        """
        device = next(self.parameters()).device
        z = torch.randn(num_samples, self.latent_dim, device=device)
        return self.decoder(z)
    
    def interpolate(
        self,
        x1: torch.Tensor,
        x2: torch.Tensor,
        steps: int = 10
    ) -> torch.Tensor:
        """
        Interpolate between two landscape designs in latent space
        
        Creates smooth transitions between designs by interpolating
        their latent representations.
        
        Args:
            x1: First landscape design
            x2: Second landscape design
            steps: Number of interpolation steps
        
        Returns:
            Tensor of interpolated designs
        """
        mu1, _ = self.encoder(x1.unsqueeze(0))
        mu2, _ = self.encoder(x2.unsqueeze(0))
        
        interpolations = []
        for alpha in np.linspace(0, 1, steps):
            z = (1 - alpha) * mu1 + alpha * mu2
            interpolations.append(self.decoder(z))
        
        return torch.cat(interpolations, dim=0)
    
    def encode(self, x: torch.Tensor) -> torch.Tensor:
        """
        Encode landscape to latent representation
        
        Returns the mean of the latent distribution (deterministic encoding).
        """
        mu, _ = self.encoder(x)
        return mu
    
    def decode(self, z: torch.Tensor) -> torch.Tensor:
        """
        Decode latent vector to landscape
        """
        return self.decoder(z)
    
    @staticmethod
    def loss_function(
        reconstruction: torch.Tensor,
        original: torch.Tensor,
        mu: torch.Tensor,
        logvar: torch.Tensor,
        kl_weight: float = 0.001
    ) -> Dict[str, torch.Tensor]:
        """
        Compute VAE loss
        
        Loss = Reconstruction Loss + KL Divergence
        
        The KL divergence regularizes the latent space to be close to N(0, I),
        enabling smooth interpolation and meaningful generation.
        
        Args:
            reconstruction: Reconstructed output
            original: Original input
            mu: Latent mean
            logvar: Latent log variance
            kl_weight: Weight for KL divergence term (beta-VAE)
        
        Returns:
            Dictionary with total loss and components
        """
        # Reconstruction loss (binary cross-entropy)
        recon_loss = F.binary_cross_entropy(
            reconstruction.view(-1),
            original.view(-1),
            reduction='sum'
        )
        
        # KL divergence: D_KL(q(z|x) || p(z))
        # = -0.5 * sum(1 + log(sigma^2) - mu^2 - sigma^2)
        kl_loss = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
        
        total_loss = recon_loss + kl_weight * kl_loss
        
        return {
            'loss': total_loss,
            'reconstruction_loss': recon_loss,
            'kl_loss': kl_loss
        }


class LandscapeVAETrainer:
    """
    Training utilities for Landscape VAE
    """
    
    def __init__(
        self,
        model: LandscapeVAE,
        learning_rate: float = 1e-3,
        device: str = 'cpu'
    ):
        self.model = model.to(device)
        self.device = device
        self.optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
        self.scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer, mode='min', factor=0.5, patience=10
        )
    
    def train_epoch(
        self,
        dataloader: DataLoader,
        kl_weight: float = 0.001
    ) -> Dict[str, float]:
        """
        Train for one epoch
        
        Returns:
            Dictionary with average losses
        """
        self.model.train()
        total_loss = 0.0
        total_recon = 0.0
        total_kl = 0.0
        num_batches = 0
        
        for batch in dataloader:
            x = batch[0].to(self.device)
            
            self.optimizer.zero_grad()
            
            reconstruction, mu, logvar = self.model(x)
            losses = LandscapeVAE.loss_function(
                reconstruction, x, mu, logvar, kl_weight
            )
            
            losses['loss'].backward()
            self.optimizer.step()
            
            total_loss += losses['loss'].item()
            total_recon += losses['reconstruction_loss'].item()
            total_kl += losses['kl_loss'].item()
            num_batches += 1
        
        return {
            'total_loss': total_loss / num_batches,
            'reconstruction_loss': total_recon / num_batches,
            'kl_loss': total_kl / num_batches
        }
    
    def generate_samples(self, num_samples: int = 16) -> np.ndarray:
        """
        Generate sample landscapes
        """
        self.model.eval()
        with torch.no_grad():
            samples = self.model.generate(num_samples)
        return samples.cpu().numpy()


def create_synthetic_landscape_data(
    num_samples: int = 1000,
    grid_size: int = 64
) -> TensorDataset:
    """
    Create synthetic landscape data for training
    
    Generates simplified urban landscape patterns with:
    - Green patches (high values)
    - Built areas (medium values)
    - Roads (low values)
    """
    np.random.seed(42)
    data = []
    
    for _ in range(num_samples):
        grid = np.zeros((grid_size, grid_size))
        
        # Add random green patches
        num_patches = np.random.randint(3, 10)
        for _ in range(num_patches):
            cx, cy = np.random.randint(10, grid_size-10, 2)
            radius = np.random.randint(5, 15)
            y, x = np.ogrid[:grid_size, :grid_size]
            mask = (x - cx)**2 + (y - cy)**2 <= radius**2
            grid[mask] = 0.8 + np.random.uniform(0, 0.2)
        
        # Add built areas (medium intensity)
        num_buildings = np.random.randint(5, 15)
        for _ in range(num_buildings):
            x1 = np.random.randint(0, grid_size-10)
            y1 = np.random.randint(0, grid_size-10)
            w = np.random.randint(3, 10)
            h = np.random.randint(3, 10)
            grid[y1:y1+h, x1:x1+w] = 0.4 + np.random.uniform(0, 0.2)
        
        # Add roads (low intensity)
        for _ in range(np.random.randint(2, 5)):
            if np.random.random() > 0.5:
                # Horizontal road
                y = np.random.randint(5, grid_size-5)
                grid[y:y+2, :] = 0.1
            else:
                # Vertical road
                x = np.random.randint(5, grid_size-5)
                grid[:, x:x+2] = 0.1
        
        data.append(grid)
    
    tensor_data = torch.FloatTensor(np.array(data))
    return TensorDataset(tensor_data)

