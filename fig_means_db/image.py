import numpy as np
import pandas as pd
import cv2
from pprint import pp
from typing import Iterator

import spectral_cube


type Coordinate = tuple[int, int]


def masks_per_figure(mask_image_path: str) -> list[np.ndarray]:
    """
    Gets the individual masks per figure in the image

    Note: Expects an image of color masks with black background

    Returns:
        list: A list of masks
    """
    masks = []
    image = cv2.imread(mask_image_path)

    if image is None:
        raise Exception(f'Not image found in {mask_image_path}')
    grey_img = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    pixels = image.reshape(-1, 3)
    unique_colors = np.unique(pixels, axis=0)

    for color in unique_colors:
        if np.all(color == [0, 0, 0]):
            continue
        
        color_maks = cv2.inRange(image, color, color)
        contours, _ = cv2.findContours(color_maks, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            individual_mask = np.zeros_like(grey_img)
            cv2.drawContours(individual_mask, [contour], -1, (255), thickness=cv2.FILLED)
            masks.append(individual_mask)
    return masks


def mask_pixels_position(mask_image: np.ndarray) -> list[Coordinate]:
    """
    Gets the pixel coordinates in the provided masks

    Note: Expects a single-channel mask (0 for background, 255 for mask)

    Returns:
        list: A list of tuples with coordinates in (y, x) or (row, col)
    """
    coordinates = np.where(mask_image != 0)
    return list(zip(coordinates[0], coordinates[1]))


def hyperspectral_pixels_from_masks(coordinate_masks: list[Coordinate],
                                    wavelengths: list[float],
                                    cube: np.ndarray) -> pd.DataFrame:
    """
    Extracts from the hs image cube the pixels defined in the coordinate_masks
    
    :param coordinate_masks: List with the positions of each interested pixel
    :param wavelengths: List of wavelengths for each pixel
    :param cube: Hyperspectral image cube
    :return: Data frame with the wavelengts as columns and filtered pixels as rows
    """
    pixels_count = len(coordinate_masks)

    hs_pixels = np.zeros((pixels_count, len(wavelengths)))
    
    for idx, coord in enumerate(coordinate_masks):
        pixel = cube[coord[0], coord[1]] # type: ignore
        hs_pixels[idx] = pixel
    
    return pd.DataFrame(hs_pixels, columns=wavelengths)


def band_means_per_image(conf: dict, clazz: int) -> Iterator[tuple[pd.DataFrame, pd.DataFrame]]:
    """
    Orchestrates the images processing
    1. Builds HS cube
    2. Reads the masks image
    3. For each mask section extracts all the pixels and their bands
    4. Calculates the mean for each band
    """
    cube = spectral_cube.build(conf['hs_image_hdr'],
                               conf['black_ref_hdr'],
                               conf['white_ref_hdr'])
    masks = masks_per_figure(conf['mask'])

    for mask in masks:
        pixels_pos = mask_pixels_position(mask)
        hs_pixels = hyperspectral_pixels_from_masks(pixels_pos, spectral_cube.wavelengths, cube)
        means = hs_pixels.mean()
        std_dev = hs_pixels.std()
        means['class'] = clazz
        std_dev['class'] = clazz
        yield means.to_frame().T, std_dev.to_frame().T
